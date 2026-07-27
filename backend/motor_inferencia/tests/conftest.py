from __future__ import annotations

import pytest

from app import crear_aplicacion
from app.dominio import construir_base_conocimiento
from app.extensiones import bd


def datos_conocimiento():
    carreras = [
        {"id": indice, "slug": slug, "nombre": nombre, "descripcion_breve": f"Descripción de {nombre}", "color": color, "habilidades": ["Habilidad"], "proximos_pasos": ["Practicar"], "orden": indice, "activa": True}
        for indice, (slug, nombre, color) in enumerate(
            [
                ("inteligencia-artificial", "Inteligencia Artificial", "#2563EB"),
                ("diseno-ui-ux", "Diseño UI/UX", "#7C3AED"),
                ("ciberseguridad", "Ciberseguridad", "#059669"),
                ("videojuegos", "Videojuegos", "#EA580C"),
            ],
            start=1,
        )
    ]
    preguntas = []
    opcion_id = 1
    regla_id = 1
    for numero in range(1, 4):
        opciones = []
        for carrera in carreras:
            opciones.append(
                {
                    "id": opcion_id,
                    "clave": f"opcion-{opcion_id}",
                    "texto": f"Respuesta para {carrera['nombre']}",
                    "orden": carrera["orden"],
                    "activa": True,
                    "reglas": [{"id": regla_id, "carrera_id": carrera["id"], "puntos": 3, "razon": f"Afinidad con {carrera['nombre']}."}],
                }
            )
            opcion_id += 1
            regla_id += 1
        preguntas.append({"id": numero, "clave": f"pregunta-{numero}", "texto": f"Pregunta {numero}", "categoria": "intereses", "orden": numero, "opciones": opciones})
    return {"version": "prueba-1", "carreras": carreras, "preguntas": preguntas}


def cuestionario_publico(datos):
    return {
        "version": datos["version"],
        "categorias": [{"clave": "intereses", "nombre": "Intereses"}],
        "total": len(datos["preguntas"]),
        "preguntas": [
            {clave: pregunta[clave] for clave in ("id", "clave", "texto", "categoria", "orden")} | {
                "opciones": [{clave: opcion[clave] for clave in ("id", "clave", "texto", "orden")} for opcion in pregunta["opciones"]]
            }
            for pregunta in datos["preguntas"]
        ],
    }


@pytest.fixture()
def aplicacion(tmp_path, monkeypatch):
    datos = datos_conocimiento()
    base = construir_base_conocimiento(datos)
    import app.rutas as rutas
    import app.servicios as servicios

    monkeypatch.setattr(servicios, "obtener_base_conocimiento", lambda: base)
    monkeypatch.setattr(servicios, "solicitar_conocimiento", lambda _ruta: cuestionario_publico(datos))
    monkeypatch.setattr(rutas, "comprobar_conocimiento", lambda: True)
    app = crear_aplicacion(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{(tmp_path / 'inferencia.sqlite').as_posix()}",
            "INICIALIZAR_BD": True,
            "SECRET_KEY": "clave-pruebas",
            "CORREO_ADMINISTRADOR": "administrador@miruta.local",
            "CONTRASENA_ADMINISTRADOR": "Cambiar123!",
            "NOMBRE_ADMINISTRADOR": "Administrador",
        }
    )
    app.config["DATOS_CONOCIMIENTO_PRUEBA"] = datos
    yield app
    with app.app_context():
        bd.session.remove()


@pytest.fixture()
def cliente(aplicacion):
    cliente = aplicacion.test_client()
    registro = cliente.post(
        "/api/autenticacion/registro",
        json={"nombre_completo": "Ana Martínez", "correo": "ana@example.com", "contrasena": "Prueba123"},
    )
    token = registro.get_json()["datos"]["token_acceso"]
    cliente.environ_base["HTTP_AUTHORIZATION"] = f"Bearer {token}"
    return cliente


@pytest.fixture()
def cuerpo_evaluacion(aplicacion):
    datos = aplicacion.config["DATOS_CONOCIMIENTO_PRUEBA"]
    return {
        "version_cuestionario": datos["version"],
        "estudiante": {"nombre_completo": "Ana Martínez", "correo": "ana@example.com", "edad": 17, "nivel_educativo": "Secundaria"},
        "respuestas": [{"pregunta_id": pregunta["id"], "opcion_id": pregunta["opciones"][0]["id"]} for pregunta in datos["preguntas"]],
    }
