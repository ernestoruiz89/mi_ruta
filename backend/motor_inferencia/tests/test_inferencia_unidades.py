from __future__ import annotations

import pytest

from app.dominio import (
    CarreraConocimiento,
    OpcionConocimiento,
    PreguntaConocimiento,
    ReglaConocimiento,
    construir_base_conocimiento,
)
from app.errores import ErrorAPI
from app.inferencia import calcular_afinidad, ejecutar_inferencia
from app.validacion import validar_cuerpo_evaluacion


def _carrera(identificador: int, nombre: str, orden: int) -> CarreraConocimiento:
    return CarreraConocimiento(
        id=identificador,
        slug=nombre.lower().replace(" ", "-"),
        nombre=nombre,
        descripcion=f"Descripción de {nombre}",
        color="#2563EB",
        habilidades=("Analizar",),
        proximos_pasos=("Practicar",),
        orden=orden,
    )


def _pregunta(
    identificador: int,
    opciones: tuple[OpcionConocimiento, ...],
) -> PreguntaConocimiento:
    return PreguntaConocimiento(
        id=identificador,
        clave=f"pregunta-{identificador}",
        texto=f"Pregunta {identificador}",
        categoria="intereses",
        orden=identificador,
        version="version-prueba",
        activa=True,
        opciones=opciones,
    )


@pytest.mark.parametrize(
    ("puntaje", "maximo", "esperado"),
    [(0, 0, 0.0), (3, 0, 0.0), (1, 3, 33.3), (3, 3, 100.0)],
)
def test_calcular_afinidad_controla_cero_y_redondeo(puntaje, maximo, esperado):
    assert calcular_afinidad(puntaje, maximo) == esperado


def test_inferencia_funciona_con_una_sola_carrera():
    carrera = _carrera(1, "Inteligencia Artificial", 1)
    regla = ReglaConocimiento(id=1, carrera_id=1, puntos=3, razon="Afinidad clara.")
    opcion = OpcionConocimiento(1, "opcion-1", "Analizar datos", 1, True, (regla,))
    pregunta = _pregunta(1, (opcion,))

    resultado = ejecutar_inferencia([pregunta], {pregunta.id: opcion}, [carrera])

    assert resultado.carrera_recomendada == carrera
    assert resultado.puntajes == {1: 3}
    assert resultado.puntajes_maximos == {1: 3}
    assert resultado.es_empate is False
    assert "3 de 3 puntos posibles" in resultado.explicacion


def test_inferencia_ignora_opciones_inactivas_y_reglas_de_carreras_ausentes():
    carrera = _carrera(1, "Ciberseguridad", 1)
    regla_valida = ReglaConocimiento(1, 1, 3, "Protege sistemas.")
    regla_ajena = ReglaConocimiento(2, 999, 100, "No debe contarse.")
    elegida = OpcionConocimiento(1, "activa", "Investigar riesgos", 1, True, (regla_valida, regla_ajena))
    inactiva = OpcionConocimiento(2, "inactiva", "Opción retirada", 2, False, (ReglaConocimiento(3, 1, 100, "Retirada"),))
    pregunta = _pregunta(1, (elegida, inactiva))

    resultado = ejecutar_inferencia([pregunta], {1: elegida}, [carrera])

    assert resultado.puntajes == {1: 3}
    assert resultado.puntajes_maximos == {1: 3}
    assert [activacion.regla.id for activacion in resultado.reglas_activadas] == [1]


@pytest.mark.parametrize("datos", [None, {}, {"version": "", "carreras": [], "preguntas": []}])
def test_construccion_rechaza_conocimiento_incompleto(datos):
    with pytest.raises(ErrorAPI) as error:
        construir_base_conocimiento(datos)

    assert error.value.codigo in {
        "base_conocimiento_invalida",
        "base_conocimiento_no_disponible",
    }
    assert error.value.estado_http == 503


def test_validacion_rechaza_respuesta_duplicada_y_opcion_de_otra_pregunta():
    carrera = _carrera(1, "Diseño", 1)
    opcion_1 = OpcionConocimiento(1, "uno", "Primera", 1, True, ())
    opcion_2 = OpcionConocimiento(2, "dos", "Segunda", 1, True, ())
    preguntas = [_pregunta(1, (opcion_1,)), _pregunta(2, (opcion_2,))]
    estudiante = {"nombre_completo": "Ana López"}

    with pytest.raises(ErrorAPI) as duplicada:
        validar_cuerpo_evaluacion(
            {
                "version_cuestionario": "version-prueba",
                "estudiante": estudiante,
                "respuestas": [
                    {"pregunta_id": 1, "opcion_id": 1},
                    {"pregunta_id": 1, "opcion_id": 1},
                ],
            },
            preguntas,
        )
    assert duplicada.value.codigo == "respuesta_duplicada"

    with pytest.raises(ErrorAPI) as opcion_ajena:
        validar_cuerpo_evaluacion(
            {
                "version_cuestionario": "version-prueba",
                "estudiante": estudiante,
                "respuestas": [
                    {"pregunta_id": 1, "opcion_id": 2},
                    {"pregunta_id": 2, "opcion_id": 2},
                ],
            },
            preguntas,
        )
    assert opcion_ajena.value.codigo == "opcion_invalida"
