from __future__ import annotations

import pytest


def _carga_carrera(nombre: str = "Computación cuántica") -> dict:
    return {
        "nombre": nombre,
        "descripcion_breve": "Estudio de algoritmos y sistemas de cómputo cuántico.",
        "color": "#2563EB",
        "habilidades": ["Matemáticas", "Investigación"],
        "proximos_pasos": ["Estudiar álgebra lineal."],
    }


def _carga_pregunta(carreras: list[dict]) -> dict:
    return {
        "texto": "¿Qué actividad técnica prefieres realizar?",
        "categoria": "habilidades",
        "opciones": [
            {
                "texto": f"Actividad relacionada con {carrera['nombre']}",
                "carrera_id": carrera["id"],
                "puntos": 3,
                "razon": "La actividad demuestra afinidad con esta carrera.",
            }
            for carrera in carreras[:2]
        ],
    }


@pytest.mark.parametrize(
    ("cambios", "codigo"),
    [
        ({"color": "azul"}, "color_invalido"),
        ({"activa": "si"}, "estado_invalido"),
        ({"habilidades": []}, "habilidades_invalido"),
        ({"campo_desconocido": True}, "campos_no_permitidos"),
    ],
)
def test_actualizacion_carrera_rechaza_datos_invalidos(cliente, cambios, codigo):
    carrera = cliente.get("/api/interno/carreras").get_json()["datos"][0]
    respuesta = cliente.put(f"/api/interno/carreras/{carrera['id']}", json=cambios)

    assert respuesta.status_code == 400
    assert respuesta.get_json()["error"]["codigo"] == codigo


def test_creacion_carrera_rechaza_nombre_duplicado_sin_importar_mayusculas(cliente):
    carrera = cliente.get("/api/interno/carreras").get_json()["datos"][0]
    respuesta = cliente.post(
        "/api/interno/carreras",
        json=_carga_carrera(carrera["nombre"].upper()),
    )

    assert respuesta.status_code == 409
    assert respuesta.get_json()["error"]["codigo"] == "carrera_duplicada"


@pytest.mark.parametrize(
    ("modificar", "codigo"),
    [
        (lambda carga: carga.update(categoria="desconocida"), "categoria_invalida"),
        (
            lambda carga: carga["opciones"][1].update(
                carrera_id=carga["opciones"][0]["carrera_id"]
            ),
            "carrera_duplicada",
        ),
        (lambda carga: carga["opciones"][0].update(puntos=True), "puntos_invalidos"),
        (lambda carga: carga.update(opciones=carga["opciones"][:1]), "opciones_invalidas"),
    ],
)
def test_creacion_pregunta_rechaza_reglas_invalidas(cliente, modificar, codigo):
    carreras = cliente.get("/api/interno/carreras").get_json()["datos"]
    carga = _carga_pregunta(carreras)
    modificar(carga)

    respuesta = cliente.post("/api/interno/preguntas", json=carga)

    assert respuesta.status_code == 400
    assert respuesta.get_json()["error"]["codigo"] == codigo


def test_edicion_pregunta_reutiliza_opciones_y_desactiva_las_retiradas(cliente):
    pregunta_original = cliente.get("/api/interno/preguntas").get_json()["datos"][0]
    version_anterior = cliente.get("/api/interno/conocimiento").get_json()["datos"]["version"]
    opciones_conservadas = pregunta_original["opciones"][:2]
    cambios = {
        "texto": "Pregunta actualizada para comprobar sus opciones",
        "categoria": "materias",
        "opciones": [
            {
                "id": opcion["id"],
                "texto": f"{opcion['texto']} actualizada",
                "carrera_id": opcion["carrera_id"],
                "puntos": opcion["puntos"] + 1,
                "razon": "Razón actualizada y suficientemente descriptiva.",
            }
            for opcion in opciones_conservadas
        ],
    }

    respuesta = cliente.put(
        f"/api/interno/preguntas/{pregunta_original['id']}", json=cambios
    )
    assert respuesta.status_code == 200
    actualizada = respuesta.get_json()["datos"]
    opciones_activas = [opcion for opcion in actualizada["opciones"] if opcion["activa"]]
    opciones_retiradas = [opcion for opcion in actualizada["opciones"] if not opcion["activa"]]

    assert {opcion["id"] for opcion in opciones_activas} == {
        opcion["id"] for opcion in opciones_conservadas
    }
    assert opciones_retiradas
    assert [opcion["orden"] for opcion in opciones_activas] == [1, 2]
    version_nueva = cliente.get("/api/interno/conocimiento").get_json()["datos"]["version"]
    assert version_nueva != version_anterior


def test_desactivar_carrera_la_excluye_del_conocimiento_y_de_sus_opciones(cliente):
    carreras = cliente.get("/api/interno/carreras").get_json()["datos"]
    carrera = carreras[0]

    respuesta = cliente.put(
        f"/api/interno/carreras/{carrera['id']}", json={"activa": False}
    )
    assert respuesta.status_code == 200

    conocimiento = cliente.get("/api/interno/conocimiento").get_json()["datos"]
    assert carrera["id"] not in {elemento["id"] for elemento in conocimiento["carreras"]}
    assert all(
        regla["carrera_id"] != carrera["id"]
        for pregunta in conocimiento["preguntas"]
        for opcion in pregunta["opciones"]
        for regla in opcion["reglas"]
    )

    preguntas_admin = cliente.get("/api/interno/preguntas").get_json()["datos"]
    opciones_carrera = [
        opcion
        for pregunta in preguntas_admin
        for opcion in pregunta["opciones"]
        if opcion["carrera_id"] == carrera["id"]
    ]
    assert opciones_carrera
    assert all(opcion["activa"] is False for opcion in opciones_carrera)


def test_configuracion_parcial_conserva_el_otro_valor_y_rechaza_campos_extra(cliente):
    primera = cliente.put(
        "/api/interno/configuracion", json={"opciones_aleatorias": True}
    )
    assert primera.status_code == 200
    assert primera.get_json()["datos"] == {
        "preguntas_aleatorias": False,
        "opciones_aleatorias": True,
    }

    segunda = cliente.put(
        "/api/interno/configuracion", json={"preguntas_aleatorias": True}
    )
    assert segunda.get_json()["datos"] == {
        "preguntas_aleatorias": True,
        "opciones_aleatorias": True,
    }

    extra = cliente.put(
        "/api/interno/configuracion", json={"orden_desconocido": True}
    )
    assert extra.status_code == 400
    assert extra.get_json()["error"]["codigo"] == "campos_no_permitidos"
