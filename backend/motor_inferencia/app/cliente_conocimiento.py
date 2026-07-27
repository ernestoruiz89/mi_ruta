from __future__ import annotations

import json
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from flask import current_app

from .dominio import BaseConocimiento, construir_base_conocimiento
from .errores import ErrorAPI


def solicitar_conocimiento(
    ruta: str, metodo: str = "GET", cuerpo: Any | None = None
) -> Any:
    url = f"{current_app.config['URL_BASE_CONOCIMIENTO']}/{ruta.lstrip('/')}"
    contenido = json.dumps(cuerpo).encode("utf-8") if cuerpo is not None else None
    solicitud = Request(
        url,
        data=contenido,
        method=metodo,
        headers={
            "Accept": "application/json",
            "Content-Type": "application/json",
            "X-Clave-Servicio": current_app.config["CLAVE_SERVICIO"],
        },
    )
    try:
        with urlopen(
            solicitud, timeout=current_app.config["TIEMPO_ESPERA_CONOCIMIENTO"]
        ) as respuesta:
            estado = respuesta.status
            contenido_respuesta = respuesta.read()
    except HTTPError as error:
        estado = error.code
        contenido_respuesta = error.read()
    except (URLError, TimeoutError, OSError) as error:
        raise ErrorAPI(
            "base_conocimiento_no_disponible",
            "La base de conocimiento no está disponible. Intenta nuevamente.",
            estado_http=503,
        ) from error
    try:
        datos = json.loads(contenido_respuesta.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as error:
        raise ErrorAPI(
            "respuesta_conocimiento_invalida",
            "La base de conocimiento devolvió una respuesta inválida.",
            estado_http=503,
        ) from error
    if not 200 <= estado < 300:
        detalle = datos.get("error", {}) if isinstance(datos, dict) else {}
        raise ErrorAPI(
            str(detalle.get("codigo", "error_base_conocimiento")),
            str(detalle.get("mensaje", "La base de conocimiento rechazó la operación.")),
            estado_http=estado,
            detalles=detalle.get("detalles"),
        )
    if not isinstance(datos, dict) or "datos" not in datos:
        raise ErrorAPI(
            "respuesta_conocimiento_invalida",
            "La base de conocimiento devolvió una respuesta incompleta.",
            estado_http=503,
        )
    return datos["datos"]


def obtener_base_conocimiento() -> BaseConocimiento:
    return construir_base_conocimiento(solicitar_conocimiento("interno/conocimiento"))


def comprobar_conocimiento() -> bool:
    url = f"{current_app.config['URL_BASE_CONOCIMIENTO']}/salud"
    try:
        with urlopen(url, timeout=current_app.config["TIEMPO_ESPERA_CONOCIMIENTO"]) as respuesta:
            return 200 <= respuesta.status < 300
    except (HTTPError, URLError, TimeoutError, OSError):
        return False
