from __future__ import annotations

from datetime import datetime, timezone
from io import BytesIO

from flask import Blueprint, jsonify as respuesta_json, request as solicitud, send_file
from sqlalchemy import text

from .administracion import (
    actualizar_usuario,
    crear_usuario,
    listar_usuarios,
)
from .autenticacion import (
    iniciar_sesion,
    registrar_usuario,
    requiere_administrador,
    requiere_autenticacion,
    serializar_usuario,
    usuario_actual,
)
from .certificado import generar_certificado
from .cliente_conocimiento import comprobar_conocimiento, solicitar_conocimiento
from .errores import ErrorAPI
from .extensiones import bd
from .servicios import (
    crear_evaluacion,
    listar_evaluaciones,
    listar_evaluaciones_publicas,
    obtener_cuestionario,
    obtener_estadisticas,
    obtener_evaluacion_por_codigo,
    serializar_evaluacion,
    verificar_acceso_evaluacion,
)


bp_api = Blueprint("api", __name__, url_prefix="/api")


def _entero_consulta(nombre: str, predeterminado: int, maximo: int) -> int:
    valor = solicitud.args.get(nombre)
    if valor is None:
        return predeterminado
    try:
        numero = int(valor)
    except (TypeError, ValueError) as error:
        raise ErrorAPI(
            "parametro_invalido",
            f"El parámetro {nombre} debe ser un número entero.",
            detalles={"parametro": nombre},
        ) from error
    if numero < 1 or numero > maximo:
        raise ErrorAPI(
            "parametro_invalido",
            f"El parámetro {nombre} debe estar entre 1 y {maximo}.",
            detalles={"parametro": nombre},
        )
    return numero


def _obtener_cuerpo_json():
    if not solicitud.is_json:
        raise ErrorAPI(
            "json_invalido",
            "La solicitud debe usar contenido JSON válido.",
        )
    cuerpo = solicitud.get_json(silent=True)
    if cuerpo is None:
        raise ErrorAPI("json_invalido", "El cuerpo JSON no es válido.")
    return cuerpo


@bp_api.get("/salud")
def salud():
    try:
        bd.session.execute(text("SELECT 1"))
    except Exception as error:
        bd.session.rollback()
        raise ErrorAPI(
            "base_datos_no_disponible",
            "No fue posible verificar la base de datos.",
            estado_http=503,
        ) from error
    fecha = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    conocimiento_disponible = comprobar_conocimiento()
    return respuesta_json(
        {"datos": {
            "estado": "ok" if conocimiento_disponible else "degradado",
            "servicio": "motor_inferencia",
            "base_datos": "ok",
            "base_conocimiento": "ok" if conocimiento_disponible else "no_disponible",
            "fecha": fecha,
        }}
    )


@bp_api.get("/cuestionario")
@requiere_autenticacion
def cuestionario():
    return respuesta_json({"datos": obtener_cuestionario()})


@bp_api.post("/autenticacion/registro")
def registro():
    usuario, token_acceso = registrar_usuario(_obtener_cuerpo_json())
    return respuesta_json(
        {
            "datos": {
                "usuario": serializar_usuario(usuario),
                "token_acceso": token_acceso,
            }
        }
    ), 201


@bp_api.post("/autenticacion/iniciar-sesion")
def acceso():
    usuario, token_acceso = iniciar_sesion(_obtener_cuerpo_json())
    return respuesta_json(
        {
            "datos": {
                "usuario": serializar_usuario(usuario),
                "token_acceso": token_acceso,
            }
        }
    )


@bp_api.get("/autenticacion/perfil")
@requiere_autenticacion
def perfil_autenticado():
    return respuesta_json({"datos": serializar_usuario(usuario_actual())})


@bp_api.post("/evaluaciones")
@requiere_autenticacion
def crear():
    evaluacion = crear_evaluacion(_obtener_cuerpo_json(), usuario_actual())
    return respuesta_json({"datos": serializar_evaluacion(evaluacion)}), 201


@bp_api.get("/evaluaciones/<codigo>")
@requiere_autenticacion
def detalle(codigo: str):
    evaluacion = obtener_evaluacion_por_codigo(codigo.strip().upper())
    verificar_acceso_evaluacion(evaluacion, usuario_actual())
    return respuesta_json({"datos": serializar_evaluacion(evaluacion)})


@bp_api.get("/evaluaciones/<codigo>/certificado")
@requiere_autenticacion
def certificado(codigo: str):
    evaluacion = obtener_evaluacion_por_codigo(codigo.strip().upper())
    verificar_acceso_evaluacion(evaluacion, usuario_actual())
    contenido = generar_certificado(serializar_evaluacion(evaluacion))
    respuesta = send_file(
        BytesIO(contenido),
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"certificado-{evaluacion.codigo}.pdf",
        conditional=False,
        max_age=0,
    )
    respuesta.headers["Cache-Control"] = "private, no-store"
    return respuesta


@bp_api.get("/evaluaciones")
@requiere_autenticacion
def historial():
    pagina = _entero_consulta("pagina", 1, 1_000_000)
    por_pagina = _entero_consulta("por_pagina", 10, 50)
    return respuesta_json(
        {
            "datos": listar_evaluaciones(
                pagina=pagina,
                por_pagina=por_pagina,
                usuario=usuario_actual(),
            )
        }
    )


@bp_api.get("/evaluaciones/resumen-publico")
def historial_publico():
    pagina = _entero_consulta("pagina", 1, 1_000_000)
    por_pagina = _entero_consulta("por_pagina", 10, 50)
    return respuesta_json(
        {
            "datos": listar_evaluaciones_publicas(
                pagina=pagina,
                por_pagina=por_pagina,
            )
        }
    )


@bp_api.get("/estadisticas/resumen-publico")
def estadisticas_publicas():
    return respuesta_json({"datos": obtener_estadisticas()})


@bp_api.get("/estadisticas")
@requiere_autenticacion
def estadisticas():
    return respuesta_json({"datos": obtener_estadisticas(usuario_actual())})


@bp_api.get("/administracion/usuarios")
@requiere_administrador
def usuarios_administracion():
    return respuesta_json({"datos": listar_usuarios()})


@bp_api.post("/administracion/usuarios")
@requiere_administrador
def nuevo_usuario():
    usuario = crear_usuario(_obtener_cuerpo_json())
    return respuesta_json({"datos": serializar_usuario(usuario)}), 201


@bp_api.put("/administracion/usuarios/<int:usuario_id>")
@requiere_administrador
def modificar_usuario(usuario_id: int):
    usuario = actualizar_usuario(
        usuario_id,
        _obtener_cuerpo_json(),
        usuario_actual(),
    )
    return respuesta_json({"datos": serializar_usuario(usuario)})


@bp_api.get("/administracion/carreras")
@requiere_administrador
def carreras_administracion():
    return respuesta_json({"datos": solicitar_conocimiento("interno/carreras")})


@bp_api.get("/administracion/configuracion")
@requiere_administrador
def configuracion_administracion():
    return respuesta_json({"datos": solicitar_conocimiento("interno/configuracion")})


@bp_api.put("/administracion/configuracion")
@requiere_administrador
def modificar_configuracion():
    datos = solicitar_conocimiento(
        "interno/configuracion", "PUT", _obtener_cuerpo_json()
    )
    return respuesta_json({"datos": datos})


@bp_api.post("/administracion/carreras")
@requiere_administrador
def nueva_carrera():
    datos = solicitar_conocimiento("interno/carreras", "POST", _obtener_cuerpo_json())
    return respuesta_json({"datos": datos}), 201


@bp_api.put("/administracion/carreras/<int:carrera_id>")
@requiere_administrador
def modificar_carrera(carrera_id: int):
    datos = solicitar_conocimiento(
        f"interno/carreras/{carrera_id}", "PUT", _obtener_cuerpo_json()
    )
    return respuesta_json({"datos": datos})


@bp_api.get("/administracion/preguntas")
@requiere_administrador
def preguntas_administracion():
    return respuesta_json({"datos": solicitar_conocimiento("interno/preguntas")})


@bp_api.post("/administracion/preguntas")
@requiere_administrador
def nueva_pregunta():
    datos = solicitar_conocimiento("interno/preguntas", "POST", _obtener_cuerpo_json())
    return respuesta_json({"datos": datos}), 201


@bp_api.put("/administracion/preguntas/<int:pregunta_id>")
@requiere_administrador
def modificar_pregunta(pregunta_id: int):
    datos = solicitar_conocimiento(
        f"interno/preguntas/{pregunta_id}", "PUT", _obtener_cuerpo_json()
    )
    return respuesta_json({"datos": datos})


@bp_api.delete("/administracion/preguntas/<int:pregunta_id>")
@requiere_administrador
def retirar_pregunta(pregunta_id: int):
    datos = solicitar_conocimiento(f"interno/preguntas/{pregunta_id}", "DELETE")
    return respuesta_json({"datos": datos})
