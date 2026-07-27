from __future__ import annotations

import os


def _como_booleano(valor: str | bool | None, predeterminado: bool = False) -> bool:
    if valor is None:
        return predeterminado
    if isinstance(valor, bool):
        return valor
    return valor.strip().lower() in {"1", "true", "verdadero", "yes", "si", "sí", "on"}


class Configuracion:
    ENTORNO_APLICACION = os.getenv("ENTORNO_APLICACION", "desarrollo").strip().lower()
    DEBUG = _como_booleano(os.getenv("FLASK_DEBUG"), ENTORNO_APLICACION == "desarrollo")
    SQLALCHEMY_DATABASE_URI = os.getenv("URL_BASE_CONOCIMIENTO", "sqlite:///conocimiento.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}
    CLAVE_SERVICIO = os.getenv("CLAVE_SERVICIO", "desarrollo-clave-interna-mi-ruta")
    VERSION_CUESTIONARIO = "1.0"
    INICIALIZAR_BD = _como_booleano(os.getenv("INICIALIZAR_BD"), ENTORNO_APLICACION == "desarrollo")
    JSON_SORT_KEYS = False
    MAX_CONTENT_LENGTH = 256 * 1024
