from __future__ import annotations

import os


def _como_booleano(valor: str | bool | None, predeterminado: bool = False) -> bool:
    if valor is None:
        return predeterminado
    if isinstance(valor, bool):
        return valor
    return valor.strip().lower() in {"1", "true", "verdadero", "yes", "si", "sí", "on"}


def _separar_origenes(valor: str | list[str] | tuple[str, ...]) -> list[str]:
    if isinstance(valor, str):
        return [origen.strip() for origen in valor.split(",") if origen.strip()]
    return [str(origen).strip() for origen in valor if str(origen).strip()]


class Configuracion:
    ENTORNO_APLICACION = os.getenv("ENTORNO_APLICACION", "desarrollo").strip().lower()
    DEBUG = _como_booleano(
        os.getenv("FLASK_DEBUG"), ENTORNO_APLICACION == "desarrollo"
    )
    SQLALCHEMY_DATABASE_URI = os.getenv("URL_BASE_INFERENCIA", "sqlite:///inferencia.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}
    SECRET_KEY = os.getenv(
        "CLAVE_SECRETA",
        "desarrollo-mi-ruta-cambiar-antes-de-publicar",
    )
    DURACION_TOKEN_SEGUNDOS = int(os.getenv("DURACION_TOKEN_SEGUNDOS", "28800"))
    URL_BASE_CONOCIMIENTO = os.getenv("URL_SERVICIO_CONOCIMIENTO", "http://127.0.0.1:5001/api").rstrip("/")
    CLAVE_SERVICIO = os.getenv("CLAVE_SERVICIO", "desarrollo-clave-interna-mi-ruta")
    TIEMPO_ESPERA_CONOCIMIENTO = float(os.getenv("TIEMPO_ESPERA_CONOCIMIENTO", "3"))
    CORREO_ADMINISTRADOR = os.getenv(
        "CORREO_ADMINISTRADOR", "administrador@miruta.local"
    ).strip().lower()
    CONTRASENA_ADMINISTRADOR = os.getenv(
        "CONTRASENA_ADMINISTRADOR", "Cambiar123!"
    )
    NOMBRE_ADMINISTRADOR = os.getenv(
        "NOMBRE_ADMINISTRADOR", "Administrador Mi Ruta"
    ).strip()
    ORIGENES_INTERFAZ = _separar_origenes(
        os.getenv(
            "ORIGENES_INTERFAZ",
            "http://localhost:5173,http://127.0.0.1:5173",
        )
    )
    INICIALIZAR_BD = _como_booleano(
        os.getenv("INICIALIZAR_BD"), ENTORNO_APLICACION == "desarrollo"
    )
    VERSION_CUESTIONARIO = "1.0"
    JSON_SORT_KEYS = False
    MAX_CONTENT_LENGTH = 256 * 1024
