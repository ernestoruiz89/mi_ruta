from __future__ import annotations

from flask import current_app
from sqlalchemy import select

from .extensiones import bd
from .modelos import Usuario


def sembrar_base_datos() -> None:
    correo = current_app.config["CORREO_ADMINISTRADOR"]
    administrador = bd.session.scalar(select(Usuario).where(Usuario.correo == correo))
    if administrador is not None:
        return
    administrador = Usuario(
        nombre_completo=current_app.config["NOMBRE_ADMINISTRADOR"],
        correo=correo,
        rol="administrador",
        activo=True,
    )
    administrador.definir_contrasena(current_app.config["CONTRASENA_ADMINISTRADOR"])
    bd.session.add(administrador)
    bd.session.commit()
