from __future__ import annotations

import re
from typing import Any

from .errores import ErrorAPI
from .dominio import OpcionConocimiento as Opcion, PreguntaConocimiento as Pregunta


PATRON_CORREO = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def _campos_inesperados(
    datos: dict[str, Any], campos_permitidos: set[str]
) -> list[str]:
    return sorted(set(datos) - campos_permitidos)


def validar_cuerpo_evaluacion(
    cuerpo: Any, preguntas: list[Pregunta]
) -> tuple[dict[str, Any], dict[int, Opcion]]:
    if not isinstance(cuerpo, dict):
        raise ErrorAPI(
            "cuerpo_invalido",
            "El cuerpo debe ser un objeto JSON.",
            detalles={"campo": "cuerpo"},
        )

    inesperados = _campos_inesperados(
        cuerpo, {"estudiante", "respuestas", "version_cuestionario"}
    )
    if inesperados:
        raise ErrorAPI(
            "campos_no_permitidos",
            "La solicitud contiene campos que el servidor no acepta.",
            detalles={"campos": inesperados},
        )

    version_recibida = cuerpo.get("version_cuestionario")
    if not isinstance(version_recibida, str) or not version_recibida.strip():
        raise ErrorAPI(
            "version_cuestionario_invalida",
            "Debe indicarse la versión del cuestionario respondido.",
            detalles={"campo": "version_cuestionario"},
        )
    version_activa = preguntas[0].version
    if version_recibida.strip() != version_activa:
        raise ErrorAPI(
            "version_cuestionario_desactualizada",
            "El cuestionario cambió. Recarga la página antes de enviar tus respuestas.",
            estado_http=409,
            detalles={
                "version_recibida": version_recibida.strip(),
                "version_activa": version_activa,
            },
        )

    estudiante = cuerpo.get("estudiante")
    if not isinstance(estudiante, dict):
        raise ErrorAPI(
            "estudiante_invalido",
            "El campo estudiante debe ser un objeto.",
            detalles={"campo": "estudiante"},
        )

    inesperados_estudiante = _campos_inesperados(
        estudiante,
        {"nombre_completo", "correo", "edad", "nivel_educativo"},
    )
    if inesperados_estudiante:
        raise ErrorAPI(
            "campos_no_permitidos",
            "Los datos del estudiante contienen campos no permitidos.",
            detalles={"campos": inesperados_estudiante},
        )

    nombre = estudiante.get("nombre_completo")
    if not isinstance(nombre, str):
        raise ErrorAPI(
            "nombre_invalido",
            "El nombre completo es obligatorio y debe ser texto.",
            detalles={"campo": "estudiante.nombre_completo"},
        )
    nombre = " ".join(nombre.split())
    if not 2 <= len(nombre) <= 120:
        raise ErrorAPI(
            "nombre_invalido",
            "El nombre completo debe tener entre 2 y 120 caracteres.",
            detalles={"campo": "estudiante.nombre_completo"},
        )

    correo = estudiante.get("correo")
    if isinstance(correo, str):
        correo = correo.strip().lower() or None
    if correo is not None and (
        not isinstance(correo, str)
        or len(correo) > 254
        or not PATRON_CORREO.fullmatch(correo)
    ):
        raise ErrorAPI(
            "correo_invalido",
            "El correo no tiene un formato válido.",
            detalles={"campo": "estudiante.correo"},
        )

    edad = estudiante.get("edad")
    if edad is not None and (
        isinstance(edad, bool) or not isinstance(edad, int) or not 10 <= edad <= 100
    ):
        raise ErrorAPI(
            "edad_invalida",
            "La edad debe ser un número entero entre 10 y 100.",
            detalles={"campo": "estudiante.edad"},
        )

    nivel_educativo = estudiante.get("nivel_educativo")
    if isinstance(nivel_educativo, str):
        nivel_educativo = " ".join(nivel_educativo.split()) or None
    if nivel_educativo is not None and (
        not isinstance(nivel_educativo, str)
        or not 2 <= len(nivel_educativo) <= 80
    ):
        raise ErrorAPI(
            "nivel_educativo_invalido",
            "El nivel educativo debe tener entre 2 y 80 caracteres.",
            detalles={"campo": "estudiante.nivel_educativo"},
        )

    respuestas = cuerpo.get("respuestas")
    if not isinstance(respuestas, list):
        raise ErrorAPI(
            "respuestas_invalidas",
            "El campo respuestas debe ser una lista.",
            detalles={"campo": "respuestas"},
        )

    preguntas_por_id = {pregunta.id: pregunta for pregunta in preguntas}
    if len(respuestas) != len(preguntas):
        raise ErrorAPI(
            "cuestionario_incompleto",
            "Debe enviarse exactamente una respuesta por cada pregunta activa.",
            detalles={
                "esperadas": len(preguntas),
                "recibidas": len(respuestas),
            },
        )

    opciones_elegidas: dict[int, Opcion] = {}
    for indice, respuesta in enumerate(respuestas):
        if not isinstance(respuesta, dict):
            raise ErrorAPI(
                "respuesta_invalida",
                "Cada respuesta debe ser un objeto.",
                detalles={"indice": indice},
            )
        inesperados_respuesta = _campos_inesperados(
            respuesta, {"pregunta_id", "opcion_id"}
        )
        if inesperados_respuesta:
            raise ErrorAPI(
                "campos_no_permitidos",
                "Una respuesta contiene campos no permitidos.",
                detalles={"indice": indice, "campos": inesperados_respuesta},
            )

        pregunta_id = respuesta.get("pregunta_id")
        opcion_id = respuesta.get("opcion_id")
        if (
            isinstance(pregunta_id, bool)
            or not isinstance(pregunta_id, int)
            or isinstance(opcion_id, bool)
            or not isinstance(opcion_id, int)
        ):
            raise ErrorAPI(
                "respuesta_invalida",
                "pregunta_id y opcion_id deben ser números enteros.",
                detalles={"indice": indice},
            )
        if pregunta_id in opciones_elegidas:
            raise ErrorAPI(
                "respuesta_duplicada",
                "No se permite responder dos veces la misma pregunta.",
                detalles={"pregunta_id": pregunta_id},
            )

        pregunta = preguntas_por_id.get(pregunta_id)
        if pregunta is None:
            raise ErrorAPI(
                "pregunta_desconocida",
                "Una respuesta corresponde a una pregunta inexistente o inactiva.",
                detalles={"pregunta_id": pregunta_id},
            )
        opcion = next(
            (
                elemento
                for elemento in pregunta.opciones
                if elemento.id == opcion_id and elemento.activa
            ),
            None,
        )
        if opcion is None:
            raise ErrorAPI(
                "opcion_invalida",
                "La opción no pertenece a la pregunta indicada.",
                detalles={"pregunta_id": pregunta_id, "opcion_id": opcion_id},
            )
        opciones_elegidas[pregunta_id] = opcion

    faltantes = sorted(set(preguntas_por_id) - set(opciones_elegidas))
    if faltantes:
        raise ErrorAPI(
            "cuestionario_incompleto",
            "Faltan respuestas para preguntas activas.",
            detalles={"preguntas_faltantes": faltantes},
        )

    datos_estudiante = {
        "nombre_completo": nombre,
        "correo": correo,
        "edad": edad,
        "nivel_educativo": nivel_educativo,
    }
    return datos_estudiante, opciones_elegidas
