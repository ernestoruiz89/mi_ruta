from __future__ import annotations

import re
from datetime import datetime, timezone
from functools import wraps
from typing import Any, Callable, TypeVar

from flask import current_app, g, request as solicitud
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from sqlalchemy import select

from .errores import ErrorAPI
from .extensiones import bd
from .modelos import Usuario


PATRON_CORREO = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
TipoFuncion = TypeVar("TipoFuncion", bound=Callable[..., Any])


def serializar_usuario(usuario: Usuario) -> dict[str, Any]:
    return {
        "id": usuario.id,
        "nombre_completo": usuario.nombre_completo,
        "correo": usuario.correo,
        "rol": usuario.rol,
        "activo": usuario.activo,
        "fecha_creacion": usuario.fecha_creacion.astimezone(timezone.utc)
        .isoformat()
        .replace("+00:00", "Z"),
        "ultimo_acceso": (
            usuario.ultimo_acceso.astimezone(timezone.utc)
            .isoformat()
            .replace("+00:00", "Z")
            if usuario.ultimo_acceso
            else None
        ),
    }


def _serializador() -> URLSafeTimedSerializer:
    return URLSafeTimedSerializer(
        current_app.config["SECRET_KEY"],
        salt="mi-ruta-autenticacion",
    )


def generar_token_acceso(usuario: Usuario) -> str:
    return _serializador().dumps({"usuario_id": usuario.id})


def _validar_nombre(valor: Any) -> str:
    if not isinstance(valor, str):
        raise ErrorAPI(
            "nombre_invalido",
            "El nombre completo es obligatorio.",
            detalles={"campo": "nombre_completo"},
        )
    nombre = " ".join(valor.split())
    if not 2 <= len(nombre) <= 120:
        raise ErrorAPI(
            "nombre_invalido",
            "El nombre completo debe tener entre 2 y 120 caracteres.",
            detalles={"campo": "nombre_completo"},
        )
    return nombre


def _validar_correo(valor: Any) -> str:
    correo = valor.strip().lower() if isinstance(valor, str) else ""
    if len(correo) > 254 or not PATRON_CORREO.fullmatch(correo):
        raise ErrorAPI(
            "correo_invalido",
            "Ingresa un correo electrónico válido.",
            detalles={"campo": "correo"},
        )
    return correo


def validar_contrasena(valor: Any) -> str:
    if not isinstance(valor, str) or not 8 <= len(valor) <= 128:
        raise ErrorAPI(
            "contrasena_invalida",
            "La contraseña debe tener entre 8 y 128 caracteres.",
            detalles={"campo": "contrasena"},
        )
    if not any(caracter.isalpha() for caracter in valor) or not any(
        caracter.isdigit() for caracter in valor
    ):
        raise ErrorAPI(
            "contrasena_invalida",
            "La contraseña debe incluir al menos una letra y un número.",
            detalles={"campo": "contrasena"},
        )
    return valor


def registrar_usuario(cuerpo: Any) -> tuple[Usuario, str]:
    if not isinstance(cuerpo, dict):
        raise ErrorAPI("cuerpo_invalido", "El cuerpo debe ser un objeto JSON.")
    campos_inesperados = sorted(
        set(cuerpo) - {"nombre_completo", "correo", "contrasena"}
    )
    if campos_inesperados:
        raise ErrorAPI(
            "campos_no_permitidos",
            "El registro contiene campos no permitidos.",
            detalles={"campos": campos_inesperados},
        )

    nombre = _validar_nombre(cuerpo.get("nombre_completo"))
    correo = _validar_correo(cuerpo.get("correo"))
    contrasena = validar_contrasena(cuerpo.get("contrasena"))
    if bd.session.scalar(select(Usuario.id).where(Usuario.correo == correo)):
        raise ErrorAPI(
            "correo_registrado",
            "Ya existe una cuenta con ese correo electrónico.",
            estado_http=409,
            detalles={"campo": "correo"},
        )

    usuario = Usuario(
        nombre_completo=nombre,
        correo=correo,
        rol="usuario",
        activo=True,
    )
    usuario.definir_contrasena(contrasena)
    bd.session.add(usuario)
    bd.session.commit()
    return usuario, generar_token_acceso(usuario)


def iniciar_sesion(cuerpo: Any) -> tuple[Usuario, str]:
    if not isinstance(cuerpo, dict):
        raise ErrorAPI("cuerpo_invalido", "El cuerpo debe ser un objeto JSON.")
    correo = _validar_correo(cuerpo.get("correo"))
    contrasena = cuerpo.get("contrasena")
    if not isinstance(contrasena, str):
        contrasena = ""

    usuario = bd.session.scalar(select(Usuario).where(Usuario.correo == correo))
    if usuario is None or not usuario.verificar_contrasena(contrasena):
        raise ErrorAPI(
            "credenciales_invalidas",
            "El correo o la contraseña no son correctos.",
            estado_http=401,
        )
    if not usuario.activo:
        raise ErrorAPI(
            "usuario_inactivo",
            "La cuenta está desactivada. Contacta al administrador.",
            estado_http=403,
        )

    usuario.ultimo_acceso = datetime.now(timezone.utc)
    bd.session.commit()
    return usuario, generar_token_acceso(usuario)


def _usuario_desde_credencial(credencial: str) -> Usuario:
    try:
        datos = _serializador().loads(
            credencial,
            max_age=current_app.config["DURACION_TOKEN_SEGUNDOS"],
        )
    except SignatureExpired as error:
        raise ErrorAPI(
            "sesion_expirada",
            "La sesión expiró. Inicia sesión nuevamente.",
            estado_http=401,
        ) from error
    except BadSignature as error:
        raise ErrorAPI(
            "credencial_invalida",
            "La credencial de acceso no es válida.",
            estado_http=401,
        ) from error

    usuario_id = datos.get("usuario_id") if isinstance(datos, dict) else None
    usuario = bd.session.get(Usuario, usuario_id) if isinstance(usuario_id, int) else None
    if usuario is None or not usuario.activo:
        raise ErrorAPI(
            "sesion_invalida",
            "La sesión ya no está disponible.",
            estado_http=401,
        )
    return usuario


def usuario_actual() -> Usuario:
    usuario = getattr(g, "usuario_actual", None)
    if usuario is None:
        raise ErrorAPI(
            "autenticacion_requerida",
            "Debes iniciar sesión para acceder a esta sección.",
            estado_http=401,
        )
    return usuario


def requiere_autenticacion(funcion: TipoFuncion) -> TipoFuncion:
    @wraps(funcion)
    def envoltura(*argumentos, **palabras_clave):
        cabecera = solicitud.headers.get("Authorization", "")
        esquema, separador, credencial = cabecera.partition(" ")
        if separador != " " or esquema.lower() != "bearer" or not credencial.strip():
            raise ErrorAPI(
                "autenticacion_requerida",
                "Debes iniciar sesión para acceder a esta sección.",
                estado_http=401,
            )
        g.usuario_actual = _usuario_desde_credencial(credencial.strip())
        return funcion(*argumentos, **palabras_clave)

    return envoltura  # type: ignore[return-value]


def requiere_administrador(funcion: TipoFuncion) -> TipoFuncion:
    @requiere_autenticacion
    @wraps(funcion)
    def envoltura(*argumentos, **palabras_clave):
        if usuario_actual().rol != "administrador":
            raise ErrorAPI(
                "permiso_denegado",
                "Esta acción requiere una cuenta de administrador.",
                estado_http=403,
            )
        return funcion(*argumentos, **palabras_clave)

    return envoltura  # type: ignore[return-value]
