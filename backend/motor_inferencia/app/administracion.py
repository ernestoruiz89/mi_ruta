from __future__ import annotations

from typing import Any

from sqlalchemy import func, select

from .autenticacion import registrar_usuario, serializar_usuario, validar_contrasena
from .errores import ErrorAPI
from .extensiones import bd
from .modelos import Evaluacion, Usuario


def listar_usuarios() -> list[dict[str, Any]]:
    conteos = dict(
        bd.session.execute(
            select(Evaluacion.usuario_id, func.count(Evaluacion.id))
            .where(Evaluacion.usuario_id.is_not(None))
            .group_by(Evaluacion.usuario_id)
        ).all()
    )
    usuarios = bd.session.scalars(
        select(Usuario).order_by(Usuario.fecha_creacion.desc(), Usuario.id.desc())
    ).all()
    return [
        {**serializar_usuario(usuario), "total_evaluaciones": conteos.get(usuario.id, 0)}
        for usuario in usuarios
    ]


def crear_usuario(cuerpo: Any) -> Usuario:
    if not isinstance(cuerpo, dict):
        raise ErrorAPI("cuerpo_invalido", "El cuerpo debe ser un objeto JSON.")
    permitidos = {"nombre_completo", "correo", "contrasena", "rol"}
    if not cuerpo or set(cuerpo) - permitidos:
        raise ErrorAPI("campos_no_permitidos", "La creación contiene campos no permitidos.")
    rol = cuerpo.get("rol", "usuario")
    if rol not in {"usuario", "administrador"}:
        raise ErrorAPI("rol_invalido", "El rol indicado no es válido.")
    usuario, _token = registrar_usuario(
        {
            "nombre_completo": cuerpo.get("nombre_completo"),
            "correo": cuerpo.get("correo"),
            "contrasena": cuerpo.get("contrasena"),
        }
    )
    usuario.rol = rol
    bd.session.commit()
    return usuario


def actualizar_usuario(usuario_id: int, cuerpo: Any, administrador: Usuario) -> Usuario:
    if not isinstance(cuerpo, dict):
        raise ErrorAPI("cuerpo_invalido", "El cuerpo debe ser un objeto JSON.")
    usuario = bd.session.get(Usuario, usuario_id)
    if usuario is None:
        raise ErrorAPI("usuario_no_encontrado", "El usuario no existe.", estado_http=404)
    campos = set(cuerpo)
    if not campos or campos - {"activo", "rol", "contrasena"}:
        raise ErrorAPI(
            "campos_no_permitidos",
            "Solo se permite actualizar el estado, el rol o la contraseña del usuario.",
        )
    if "activo" in cuerpo:
        if not isinstance(cuerpo["activo"], bool):
            raise ErrorAPI("estado_invalido", "El estado activo debe ser booleano.")
        if usuario.id == administrador.id and cuerpo["activo"] is False:
            raise ErrorAPI("operacion_no_permitida", "No puedes desactivar tu propia cuenta.")
        usuario.activo = cuerpo["activo"]
    if "rol" in cuerpo:
        if cuerpo["rol"] not in {"usuario", "administrador"}:
            raise ErrorAPI("rol_invalido", "El rol indicado no es válido.")
        if usuario.id == administrador.id and cuerpo["rol"] != "administrador":
            raise ErrorAPI("operacion_no_permitida", "No puedes retirar tu propio rol.")
        usuario.rol = cuerpo["rol"]
    if "contrasena" in cuerpo:
        usuario.definir_contrasena(validar_contrasena(cuerpo["contrasena"]))
    bd.session.commit()
    return usuario
