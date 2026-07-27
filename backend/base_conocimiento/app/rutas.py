from __future__ import annotations

import hmac
from datetime import datetime, timezone

from flask import Blueprint, current_app, jsonify, request
from sqlalchemy import text

from .administracion import (
    actualizar_carrera,
    actualizar_pregunta,
    crear_carrera,
    crear_pregunta,
    desactivar_pregunta,
    listar_carreras_administracion,
    listar_preguntas_administracion,
    serializar_carrera,
    serializar_pregunta_administracion,
)
from .conocimiento import (
    actualizar_configuracion,
    obtener_conocimiento_completo,
    obtener_configuracion,
    obtener_cuestionario,
)
from .errores import ErrorAPI
from .extensiones import bd


bp_api = Blueprint("api_conocimiento", __name__, url_prefix="/api")


def _exigir_clave_servicio() -> None:
    recibida = request.headers.get("X-Clave-Servicio", "")
    esperada = str(current_app.config["CLAVE_SERVICIO"])
    if not recibida or not hmac.compare_digest(recibida, esperada):
        raise ErrorAPI(
            "servicio_no_autorizado",
            "La credencial interna del servicio no es válida.",
            estado_http=401,
        )


def _cuerpo_json():
    if not request.is_json:
        raise ErrorAPI("contenido_no_soportado", "La solicitud debe usar JSON.", estado_http=415)
    cuerpo = request.get_json(silent=True)
    if cuerpo is None:
        raise ErrorAPI("json_invalido", "El cuerpo JSON no es válido.")
    return cuerpo


@bp_api.get("/salud")
def salud():
    bd.session.execute(text("SELECT 1"))
    return jsonify(
        {
            "datos": {
                "estado": "ok",
                "servicio": "base_conocimiento",
                "base_datos": "ok",
                "fecha": datetime.now(timezone.utc).isoformat(),
            }
        }
    )


@bp_api.get("/interno/cuestionario")
def cuestionario():
    _exigir_clave_servicio()
    return jsonify({"datos": obtener_cuestionario()})


@bp_api.get("/interno/conocimiento")
def conocimiento():
    _exigir_clave_servicio()
    return jsonify({"datos": obtener_conocimiento_completo()})


@bp_api.get("/interno/configuracion")
def configuracion():
    _exigir_clave_servicio()
    return jsonify({"datos": obtener_configuracion()})


@bp_api.put("/interno/configuracion")
def modificar_configuracion():
    _exigir_clave_servicio()
    return jsonify({"datos": actualizar_configuracion(_cuerpo_json())})


@bp_api.get("/interno/carreras")
def carreras():
    _exigir_clave_servicio()
    return jsonify({"datos": listar_carreras_administracion()})


@bp_api.post("/interno/carreras")
def nueva_carrera():
    _exigir_clave_servicio()
    carrera = crear_carrera(_cuerpo_json())
    return jsonify({"datos": serializar_carrera(carrera)}), 201


@bp_api.put("/interno/carreras/<int:carrera_id>")
def modificar_carrera(carrera_id: int):
    _exigir_clave_servicio()
    return jsonify({"datos": serializar_carrera(actualizar_carrera(carrera_id, _cuerpo_json()))})


@bp_api.get("/interno/preguntas")
def preguntas():
    _exigir_clave_servicio()
    return jsonify({"datos": listar_preguntas_administracion()})


@bp_api.post("/interno/preguntas")
def nueva_pregunta():
    _exigir_clave_servicio()
    pregunta = crear_pregunta(_cuerpo_json())
    return jsonify({"datos": serializar_pregunta_administracion(pregunta)}), 201


@bp_api.put("/interno/preguntas/<int:pregunta_id>")
def modificar_pregunta(pregunta_id: int):
    _exigir_clave_servicio()
    pregunta = actualizar_pregunta(pregunta_id, _cuerpo_json())
    return jsonify({"datos": serializar_pregunta_administracion(pregunta)})


@bp_api.delete("/interno/preguntas/<int:pregunta_id>")
def eliminar_pregunta(pregunta_id: int):
    _exigir_clave_servicio()
    return jsonify({"datos": serializar_pregunta_administracion(desactivar_pregunta(pregunta_id))})
