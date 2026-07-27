from __future__ import annotations


def _cliente_administrador(aplicacion):
    cliente = aplicacion.test_client()
    acceso = cliente.post(
        "/api/autenticacion/iniciar-sesion",
        json={
            "correo": "administrador@miruta.local",
            "contrasena": "Cambiar123!",
        },
    )
    cliente.environ_base["HTTP_AUTHORIZATION"] = (
        f"Bearer {acceso.get_json()['datos']['token_acceso']}"
    )
    return cliente


def test_registro_normaliza_datos_y_rechaza_correo_duplicado(aplicacion):
    cliente = aplicacion.test_client()
    carga = {
        "nombre_completo": "  Luis   Pérez  ",
        "correo": " LUIS@EXAMPLE.COM ",
        "contrasena": "Prueba123",
    }

    creada = cliente.post("/api/autenticacion/registro", json=carga)
    assert creada.status_code == 201
    usuario = creada.get_json()["datos"]["usuario"]
    assert usuario["nombre_completo"] == "Luis Pérez"
    assert usuario["correo"] == "luis@example.com"

    duplicada = cliente.post("/api/autenticacion/registro", json=carga)
    assert duplicada.status_code == 409
    assert duplicada.get_json()["error"]["codigo"] == "correo_registrado"


def test_registro_rechaza_contrasenas_debiles(aplicacion):
    cliente = aplicacion.test_client()
    for contrasena in ("corta1", "sololetras", "12345678"):
        respuesta = cliente.post(
            "/api/autenticacion/registro",
            json={
                "nombre_completo": "Luis Pérez",
                "correo": f"{contrasena}@example.com",
                "contrasena": contrasena,
            },
        )
        assert respuesta.status_code == 400
        assert respuesta.get_json()["error"]["codigo"] == "contrasena_invalida"


def test_usuario_normal_no_puede_entrar_a_administracion(cliente):
    respuesta = cliente.get("/api/administracion/usuarios")
    assert respuesta.status_code == 403
    assert respuesta.get_json()["error"]["codigo"] == "permiso_denegado"


def test_administrador_crea_usuario_y_cambia_su_contrasena(aplicacion):
    administrador = _cliente_administrador(aplicacion)
    creada = administrador.post(
        "/api/administracion/usuarios",
        json={
            "nombre_completo": "María Gómez",
            "correo": "maria@example.com",
            "contrasena": "Inicial123",
            "rol": "usuario",
        },
    )
    assert creada.status_code == 201
    usuario_id = creada.get_json()["datos"]["id"]

    cambio = administrador.put(
        f"/api/administracion/usuarios/{usuario_id}",
        json={"contrasena": "Nueva456"},
    )
    assert cambio.status_code == 200

    visitante = aplicacion.test_client()
    anterior = visitante.post(
        "/api/autenticacion/iniciar-sesion",
        json={"correo": "maria@example.com", "contrasena": "Inicial123"},
    )
    nueva = visitante.post(
        "/api/autenticacion/iniciar-sesion",
        json={"correo": "maria@example.com", "contrasena": "Nueva456"},
    )
    assert anterior.status_code == 401
    assert nueva.status_code == 200


def test_administrador_no_puede_desactivarse_ni_quitarse_el_rol(aplicacion):
    administrador = _cliente_administrador(aplicacion)
    perfil = administrador.get("/api/autenticacion/perfil").get_json()["datos"]

    for cambio in ({"activo": False}, {"rol": "usuario"}):
        respuesta = administrador.put(
            f"/api/administracion/usuarios/{perfil['id']}", json=cambio
        )
        assert respuesta.status_code == 400
        assert respuesta.get_json()["error"]["codigo"] == "operacion_no_permitida"


def test_credencial_invalida_y_paginacion_vacia_no_producen_error_500(aplicacion):
    invalida = aplicacion.test_client()
    invalida.environ_base["HTTP_AUTHORIZATION"] = "Bearer token-invalido"
    respuesta = invalida.get("/api/autenticacion/perfil")
    assert respuesta.status_code == 401
    assert respuesta.get_json()["error"]["codigo"] == "credencial_invalida"

    administrador = _cliente_administrador(aplicacion)
    historial = administrador.get("/api/evaluaciones?pagina=999&por_pagina=20")
    assert historial.status_code == 200
    assert historial.get_json()["datos"]["elementos"] == []
    assert historial.get_json()["datos"]["paginacion"]["total"] == 0

    parametro_invalido = administrador.get("/api/evaluaciones?por_pagina=0")
    assert parametro_invalido.status_code == 400
    assert parametro_invalido.get_json()["error"]["codigo"] == "parametro_invalido"
