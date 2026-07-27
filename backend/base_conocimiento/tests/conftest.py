from __future__ import annotations

import pytest

from app import crear_aplicacion
from app.extensiones import bd


@pytest.fixture()
def aplicacion(tmp_path):
    app = crear_aplicacion(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{(tmp_path / 'conocimiento.sqlite').as_posix()}",
            "INICIALIZAR_BD": True,
            "CLAVE_SERVICIO": "clave-pruebas",
        }
    )
    yield app
    with app.app_context():
        bd.session.remove()


@pytest.fixture()
def cliente(aplicacion):
    cliente = aplicacion.test_client()
    cliente.environ_base["HTTP_X_CLAVE_SERVICIO"] = "clave-pruebas"
    return cliente
