from __future__ import annotations

from pathlib import Path
from typing import Any

import click
from flask import Flask
from flask_migrate import upgrade as aplicar_migraciones

from .comandos import registrar_comandos
from .configuracion import Configuracion, _separar_origenes
from .errores import registrar_manejadores_errores
from .extensiones import bd, cors, migraciones


def crear_aplicacion(configuracion_pruebas: dict[str, Any] | None = None) -> Flask:
    raiz = Path(__file__).resolve().parents[1]
    aplicacion = Flask(__name__, instance_relative_config=True, instance_path=str(raiz / "instance"))
    aplicacion.config.from_object(Configuracion)
    if configuracion_pruebas:
        aplicacion.config.update(configuracion_pruebas)
    aplicacion.config["ORIGENES_INTERFAZ"] = _separar_origenes(aplicacion.config["ORIGENES_INTERFAZ"])
    Path(aplicacion.instance_path).mkdir(parents=True, exist_ok=True)

    bd.init_app(aplicacion)
    migraciones.init_app(aplicacion, bd, directory=str(raiz / "migraciones"), compare_type=True, render_as_batch=True)
    cors.init_app(aplicacion, resources={r"/api/*": {"origins": aplicacion.config["ORIGENES_INTERFAZ"]}})

    from .rutas import bp_api

    aplicacion.register_blueprint(bp_api)
    registrar_manejadores_errores(aplicacion)
    registrar_comandos(aplicacion)

    @aplicacion.cli.command("sembrar")
    def sembrar() -> None:
        from .semillas import sembrar_base_datos

        if aplicacion.config.get("TESTING"):
            bd.create_all()
        else:
            aplicar_migraciones(directory=str(raiz / "migraciones"))
        sembrar_base_datos()
        click.echo("Motor de inferencia preparado.")

    if aplicacion.config.get("INICIALIZAR_BD", False):
        from .semillas import sembrar_base_datos

        with aplicacion.app_context():
            bd.create_all()
            try:
                if not aplicacion.config.get("TESTING"):
                    aplicar_migraciones(directory=str(raiz / "migraciones"))
            except Exception:
                pass
            sembrar_base_datos()
    return aplicacion
