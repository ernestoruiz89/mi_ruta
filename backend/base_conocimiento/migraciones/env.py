from __future__ import annotations

from logging.config import fileConfig

from alembic import context
from flask import current_app


config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

metadatos_objetivo = current_app.extensions["migrate"].db.metadata


def ejecutar_migraciones_sin_conexion() -> None:
    motor = current_app.extensions["migrate"].db.engine
    context.configure(
        url=motor.url.render_as_string(hide_password=False).replace("%", "%%"),
        target_metadata=metadatos_objetivo,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
        render_as_batch=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def ejecutar_migraciones_con_conexion() -> None:
    motor = current_app.extensions["migrate"].db.engine
    with motor.connect() as conexion:
        context.configure(
            connection=conexion,
            target_metadata=metadatos_objetivo,
            compare_type=True,
            render_as_batch=True,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    ejecutar_migraciones_sin_conexion()
else:
    ejecutar_migraciones_con_conexion()
