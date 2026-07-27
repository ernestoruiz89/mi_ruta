from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from flask import Flask, current_app, jsonify, request
from werkzeug.exceptions import HTTPException


@dataclass
class ErrorAPI(Exception):
    codigo: str
    mensaje: str
    estado_http: int = 400
    detalles: Any | None = None

    def __post_init__(self) -> None:
        super().__init__(self.mensaje)

    def como_diccionario(self) -> dict[str, Any]:
        error: dict[str, Any] = {"codigo": self.codigo, "mensaje": self.mensaje}
        if self.detalles is not None:
            error["detalles"] = self.detalles
        return {"error": error}


def registrar_manejadores_errores(aplicacion: Flask) -> None:
    @aplicacion.errorhandler(ErrorAPI)
    def manejar_error_api(error: ErrorAPI):
        return jsonify(error.como_diccionario()), error.estado_http

    @aplicacion.errorhandler(404)
    def manejar_no_encontrado(error):
        if request.path.startswith("/api"):
            return (
                jsonify(
                    {
                        "error": {
                            "codigo": "ruta_no_encontrada",
                            "mensaje": "La ruta solicitada no existe.",
                        }
                    }
                ),
                404,
            )
        return error

    @aplicacion.errorhandler(405)
    def manejar_metodo_no_permitido(error):
        if request.path.startswith("/api"):
            return (
                jsonify(
                    {
                        "error": {
                            "codigo": "metodo_no_permitido",
                            "mensaje": "El método HTTP no está permitido para esta ruta.",
                        }
                    }
                ),
                405,
            )
        return error

    @aplicacion.errorhandler(413)
    def manejar_cuerpo_demasiado_grande(error):
        if request.path.startswith("/api"):
            return (
                jsonify(
                    {
                        "error": {
                            "codigo": "cuerpo_demasiado_grande",
                            "mensaje": "El cuerpo de la solicitud es demasiado grande.",
                        }
                    }
                ),
                413,
            )
        return error

    @aplicacion.errorhandler(Exception)
    def manejar_error_inesperado(error):
        if isinstance(error, HTTPException) or not request.path.startswith("/api"):
            return error
        current_app.logger.exception("Error no controlado en la API", exc_info=error)
        return (
            jsonify(
                {
                    "error": {
                        "codigo": "error_interno",
                        "mensaje": "Ocurrió un error interno al procesar la solicitud.",
                    }
                }
            ),
            500,
        )
