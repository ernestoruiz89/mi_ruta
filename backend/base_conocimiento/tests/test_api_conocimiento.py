from __future__ import annotations


def test_api_interna_exige_clave(aplicacion):
    respuesta = aplicacion.test_client().get("/api/interno/conocimiento")
    assert respuesta.status_code == 401
    assert respuesta.get_json()["error"]["codigo"] == "servicio_no_autorizado"


def test_semillas_entregan_cuestionario_y_reglas(cliente):
    cuestionario = cliente.get("/api/interno/cuestionario")
    assert cuestionario.status_code == 200
    assert cuestionario.get_json()["datos"]["total"] == 9

    conocimiento = cliente.get("/api/interno/conocimiento").get_json()["datos"]
    assert len(conocimiento["carreras"]) == 4
    assert len(conocimiento["preguntas"]) == 9
    assert all(opcion["reglas"] for pregunta in conocimiento["preguntas"] for opcion in pregunta["opciones"])


def test_crud_carrera_actualiza_version(cliente):
    version_anterior = cliente.get("/api/interno/conocimiento").get_json()["datos"]["version"]
    creada = cliente.post(
        "/api/interno/carreras",
        json={
            "nombre": "Computación en la nube",
            "descripcion_breve": "Servicios distribuidos y plataformas de nube.",
            "color": "#0F766E",
            "habilidades": ["Linux"],
            "proximos_pasos": ["Crear un servicio pequeño."],
        },
    )
    assert creada.status_code == 201
    carrera = creada.get_json()["datos"]
    assert carrera["nombre"] == "Computación en la nube"
    conocimiento = cliente.get("/api/interno/conocimiento").get_json()["datos"]
    assert carrera["id"] not in {elemento["id"] for elemento in conocimiento["carreras"]}
    assert cliente.put(
        f"/api/interno/carreras/{carrera['id']}", json={"activa": False}
    ).status_code == 200
    version_nueva = cliente.get("/api/interno/conocimiento").get_json()["datos"]["version"]
    assert version_nueva != version_anterior


def test_crud_pregunta(cliente):
    carreras = cliente.get("/api/interno/carreras").get_json()["datos"][:2]
    creada = cliente.post(
        "/api/interno/preguntas",
        json={
            "texto": "¿Qué tipo de proyecto prefieres construir?",
            "categoria": "intereses",
            "opciones": [
                {"texto": f"Proyecto de {carrera['nombre']}", "carrera_id": carrera["id"], "puntos": 3, "razon": "Muestra afinidad con esta carrera."}
                for carrera in carreras
            ],
        },
    )
    assert creada.status_code == 201
    pregunta = creada.get_json()["datos"]
    assert len(pregunta["opciones"]) == 2
    assert cliente.delete(f"/api/interno/preguntas/{pregunta['id']}").status_code == 200


def test_configuracion_cambia_entre_orden_fijo_y_aleatorio(cliente, monkeypatch):
    configuracion = cliente.get("/api/interno/configuracion")
    assert configuracion.get_json()["datos"] == {
        "preguntas_aleatorias": False,
        "opciones_aleatorias": False,
    }
    fijo = cliente.get("/api/interno/cuestionario").get_json()["datos"]
    assert [pregunta["orden"] for pregunta in fijo["preguntas"]] == list(range(1, 10))
    assert [opcion["orden"] for opcion in fijo["preguntas"][0]["opciones"]] == [1, 2, 3, 4]

    import app.conocimiento as conocimiento

    monkeypatch.setattr(conocimiento.random, "shuffle", lambda elementos: elementos.reverse())
    actualizada = cliente.put(
        "/api/interno/configuracion",
        json={"preguntas_aleatorias": True, "opciones_aleatorias": True},
    )
    assert actualizada.status_code == 200
    aleatorio = cliente.get("/api/interno/cuestionario").get_json()["datos"]
    assert [pregunta["orden"] for pregunta in aleatorio["preguntas"]] == list(range(9, 0, -1))
    assert [opcion["orden"] for opcion in aleatorio["preguntas"][0]["opciones"]] == [4, 3, 2, 1]
    assert {pregunta["id"] for pregunta in aleatorio["preguntas"]} == {
        pregunta["id"] for pregunta in fijo["preguntas"]
    }
    assert len({pregunta["id"] for pregunta in aleatorio["preguntas"]}) == aleatorio["total"]


def test_orden_aleatorio_no_repite_preguntas_ni_opciones(cliente):
    fijo = cliente.get("/api/interno/cuestionario").get_json()["datos"]
    ids_preguntas_esperados = {pregunta["id"] for pregunta in fijo["preguntas"]}
    ids_opciones_esperados = {
        pregunta["id"]: {opcion["id"] for opcion in pregunta["opciones"]}
        for pregunta in fijo["preguntas"]
    }
    respuesta = cliente.put(
        "/api/interno/configuracion",
        json={"preguntas_aleatorias": True, "opciones_aleatorias": True},
    )
    assert respuesta.status_code == 200

    for _ in range(30):
        cuestionario = cliente.get("/api/interno/cuestionario").get_json()["datos"]
        ids_preguntas = [pregunta["id"] for pregunta in cuestionario["preguntas"]]
        assert len(ids_preguntas) == cuestionario["total"]
        assert len(ids_preguntas) == len(set(ids_preguntas))
        assert set(ids_preguntas) == ids_preguntas_esperados

        for pregunta in cuestionario["preguntas"]:
            ids_opciones = [opcion["id"] for opcion in pregunta["opciones"]]
            assert len(ids_opciones) == len(set(ids_opciones))
            assert set(ids_opciones) == ids_opciones_esperados[pregunta["id"]]


def test_configuracion_rechaza_valores_no_booleanos(cliente):
    respuesta = cliente.put(
        "/api/interno/configuracion", json={"preguntas_aleatorias": "si"}
    )
    assert respuesta.status_code == 400
    assert respuesta.get_json()["error"]["codigo"] == "configuracion_invalida"
