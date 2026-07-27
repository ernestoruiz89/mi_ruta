from __future__ import annotations

from app.extensiones import bd
from app.modelos import Usuario


def test_restablece_contrasena_del_administrador(aplicacion):
    resultado = aplicacion.test_cli_runner().invoke(
        args=[
            "restablecer-clave-admin",
            "--correo",
            "administrador@miruta.local",
        ],
        input="NuevaClave456\nNuevaClave456\n",
    )

    assert resultado.exit_code == 0
    assert "Contraseña restablecida" in resultado.output
    cliente = aplicacion.test_client()
    assert cliente.post(
        "/api/autenticacion/iniciar-sesion",
        json={
            "correo": "administrador@miruta.local",
            "contrasena": "NuevaClave456",
        },
    ).status_code == 200


def test_restablecimiento_rechaza_correo_inexistente(aplicacion):
    resultado = aplicacion.test_cli_runner().invoke(
        args=["restablecer-clave-admin", "--correo", "nadie@example.com"]
    )

    assert resultado.exit_code != 0
    assert "No existe una cuenta" in resultado.output


def test_restablecimiento_rechaza_cuenta_sin_rol_administrador(aplicacion):
    with aplicacion.app_context():
        usuario = Usuario(
            nombre_completo="Usuario normal",
            correo="usuario@example.com",
            rol="usuario",
            activo=True,
        )
        usuario.definir_contrasena("ClaveInicial123")
        bd.session.add(usuario)
        bd.session.commit()

    resultado = aplicacion.test_cli_runner().invoke(
        args=["restablecer-clave-admin", "--correo", "usuario@example.com"]
    )

    assert resultado.exit_code != 0
    assert "no tiene el rol de administrador" in resultado.output
