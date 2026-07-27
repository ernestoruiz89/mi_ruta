from __future__ import annotations

from app.errores import ErrorAPI


def test_salud_identifica_ambos_componentes(aplicacion):
    datos = aplicacion.test_client().get("/api/salud").get_json()["datos"]
    assert datos["servicio"] == "motor_inferencia"
    assert datos["base_conocimiento"] == "ok"


def test_cuestionario_y_evaluacion_determinista(cliente, cuerpo_evaluacion):
    assert cliente.get("/api/cuestionario").get_json()["datos"]["total"] == 3
    primera = cliente.post("/api/evaluaciones", json=cuerpo_evaluacion)
    segunda = cliente.post("/api/evaluaciones", json=cuerpo_evaluacion)
    assert primera.status_code == 201
    assert primera.get_json()["datos"]["recomendacion"]["carrera"]["slug"] == "inteligencia-artificial"
    assert primera.get_json()["datos"]["recomendacion"] == segunda.get_json()["datos"]["recomendacion"]


def test_historial_estadisticas_y_certificado(cliente, cuerpo_evaluacion):
    creada = cliente.post("/api/evaluaciones", json=cuerpo_evaluacion).get_json()["datos"]
    historial = cliente.get("/api/evaluaciones").get_json()["datos"]
    assert historial["paginacion"]["total"] == 1
    assert cliente.get("/api/estadisticas").get_json()["datos"]["total_evaluaciones"] == 1
    certificado = cliente.get(f"/api/evaluaciones/{creada['codigo']}/certificado")
    assert certificado.status_code == 200
    assert certificado.data.startswith(b"%PDF")


def test_version_desactualizada(cliente, cuerpo_evaluacion):
    cuerpo_evaluacion["version_cuestionario"] = "anterior"
    respuesta = cliente.post("/api/evaluaciones", json=cuerpo_evaluacion)
    assert respuesta.status_code == 409
    assert respuesta.get_json()["error"]["codigo"] == "version_cuestionario_desactualizada"


def test_empate_se_informa_y_se_resuelve_de_forma_estable(
    aplicacion, cliente, cuerpo_evaluacion
):
    datos = aplicacion.config["DATOS_CONOCIMIENTO_PRUEBA"]
    cuerpo_evaluacion["respuestas"] = [
        {
            "pregunta_id": pregunta["id"],
            "opcion_id": pregunta["opciones"][indice]["id"],
        }
        for indice, pregunta in enumerate(datos["preguntas"])
    ]
    resultado = cliente.post("/api/evaluaciones", json=cuerpo_evaluacion).get_json()["datos"]
    assert resultado["es_empate"] is True
    assert resultado["recomendacion"]["carrera"]["slug"] == "inteligencia-artificial"
    assert len(resultado["carreras_empatadas"]) == 3


def test_conocimiento_caido_no_afecta_autenticacion_ni_historial(aplicacion, monkeypatch):
    import app.servicios as servicios

    def no_disponible():
        raise ErrorAPI("base_conocimiento_no_disponible", "No disponible", estado_http=503)

    monkeypatch.setattr(servicios, "obtener_base_conocimiento", no_disponible)
    cliente = aplicacion.test_client()
    login = cliente.post("/api/autenticacion/iniciar-sesion", json={"correo": "administrador@miruta.local", "contrasena": "Cambiar123!"})
    assert login.status_code == 200
    cliente.environ_base["HTTP_AUTHORIZATION"] = f"Bearer {login.get_json()['datos']['token_acceso']}"
    assert cliente.get("/api/evaluaciones").status_code == 200


def test_cuestionario_devuelve_503_si_conocimiento_no_responde(cliente, monkeypatch):
    import app.servicios as servicios

    def no_disponible(_ruta):
        raise ErrorAPI(
            "base_conocimiento_no_disponible", "No disponible", estado_http=503
        )

    monkeypatch.setattr(servicios, "solicitar_conocimiento", no_disponible)
    respuesta = cliente.get("/api/cuestionario")
    assert respuesta.status_code == 503
    assert respuesta.get_json()["error"]["codigo"] == "base_conocimiento_no_disponible"


def test_administrador_reenvia_gestion_de_conocimiento(aplicacion, monkeypatch):
    import app.rutas as rutas

    recibidas = []

    def simular(ruta, metodo="GET", cuerpo=None):
        recibidas.append((ruta, metodo, cuerpo))
        return [] if metodo == "GET" else {"id": 10, **(cuerpo or {})}

    monkeypatch.setattr(rutas, "solicitar_conocimiento", simular)
    cliente = aplicacion.test_client()
    login = cliente.post(
        "/api/autenticacion/iniciar-sesion",
        json={"correo": "administrador@miruta.local", "contrasena": "Cambiar123!"},
    )
    cliente.environ_base["HTTP_AUTHORIZATION"] = (
        f"Bearer {login.get_json()['datos']['token_acceso']}"
    )
    assert cliente.get("/api/administracion/carreras").status_code == 200
    assert cliente.post(
        "/api/administracion/carreras",
        json={"nombre": "Nueva carrera"},
    ).status_code == 201
    assert recibidas == [
        ("interno/carreras", "GET", None),
        ("interno/carreras", "POST", {"nombre": "Nueva carrera"}),
    ]


def test_administrador_configura_orden_del_cuestionario(aplicacion, monkeypatch):
    import app.rutas as rutas

    recibidas = []

    def simular(ruta, metodo="GET", cuerpo=None):
        recibidas.append((ruta, metodo, cuerpo))
        return {
            "preguntas_aleatorias": bool((cuerpo or {}).get("preguntas_aleatorias")),
            "opciones_aleatorias": False,
        }

    monkeypatch.setattr(rutas, "solicitar_conocimiento", simular)
    cliente = aplicacion.test_client()
    login = cliente.post(
        "/api/autenticacion/iniciar-sesion",
        json={"correo": "administrador@miruta.local", "contrasena": "Cambiar123!"},
    )
    cliente.environ_base["HTTP_AUTHORIZATION"] = (
        f"Bearer {login.get_json()['datos']['token_acceso']}"
    )
    assert cliente.get("/api/administracion/configuracion").status_code == 200
    cambio = cliente.put(
        "/api/administracion/configuracion",
        json={"preguntas_aleatorias": True},
    )
    assert cambio.status_code == 200
    assert cambio.get_json()["datos"]["preguntas_aleatorias"] is True
    assert recibidas == [
        ("interno/configuracion", "GET", None),
        ("interno/configuracion", "PUT", {"preguntas_aleatorias": True}),
    ]


def test_visitante_solo_ve_resumen_publico(aplicacion, cliente, cuerpo_evaluacion):
    creada = cliente.post("/api/evaluaciones", json=cuerpo_evaluacion).get_json()["datos"]
    visitante = aplicacion.test_client()
    assert visitante.get("/api/evaluaciones").status_code == 401
    publico = visitante.get("/api/evaluaciones/resumen-publico")
    assert publico.status_code == 200
    texto = publico.get_data(as_text=True)
    assert creada["codigo"] not in texto
    assert "Ana Martínez" not in texto
