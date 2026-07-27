from __future__ import annotations

import click
from flask import Flask
from sqlalchemy import select

from .autenticacion import validar_contrasena
from .errores import ErrorAPI
from .extensiones import bd
from .modelos import Usuario


def registrar_comandos(aplicacion: Flask) -> None:
    @aplicacion.cli.command("restablecer-clave-admin")
    @click.option(
        "--correo",
        help="Correo de la cuenta administradora. Si se omite, se solicitará.",
    )
    def restablecer_clave_admin(correo: str | None) -> None:
        """Restablece de forma interactiva la contraseña de un administrador."""
        correo_normalizado = (
            correo
            or click.prompt(
                "Correo del administrador",
                default=aplicacion.config["CORREO_ADMINISTRADOR"],
            )
        ).strip().lower()

        administrador = bd.session.scalar(
            select(Usuario).where(Usuario.correo == correo_normalizado)
        )
        if administrador is None:
            raise click.ClickException(
                "No existe una cuenta con ese correo electrónico."
            )
        if administrador.rol != "administrador":
            raise click.ClickException(
                "La cuenta indicada no tiene el rol de administrador."
            )

        nueva_contrasena = click.prompt(
            "Nueva contraseña",
            hide_input=True,
            confirmation_prompt="Repite la nueva contraseña",
        )
        try:
            nueva_contrasena = validar_contrasena(nueva_contrasena)
        except ErrorAPI as error:
            raise click.ClickException(error.mensaje) from error

        administrador.definir_contrasena(nueva_contrasena)
        bd.session.commit()
        click.echo(f"Contraseña restablecida para {administrador.correo}.")
        if not administrador.activo:
            click.echo(
                "Aviso: la cuenta continúa desactivada y no podrá iniciar sesión."
            )
