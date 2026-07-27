from __future__ import annotations

import random
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from .errores import ErrorAPI
from .extensiones import bd
from .modelos import Carrera, ConfiguracionCuestionario, Opcion, Pregunta


CATEGORIAS = (
    {"clave": "intereses", "nombre": "Intereses", "descripcion": "Actividades y problemas que despiertan tu curiosidad."},
    {"clave": "habilidades", "nombre": "Habilidades", "descripcion": "Formas de razonar, crear, investigar y resolver."},
    {"clave": "materias", "nombre": "Materias favoritas", "descripcion": "Áreas académicas que disfrutas estudiar."},
)


def _preguntas_activas() -> list[Pregunta]:
    return list(
        bd.session.scalars(
            select(Pregunta)
            .where(Pregunta.activa.is_(True))
            .options(selectinload(Pregunta.opciones).selectinload(Opcion.reglas))
            .order_by(Pregunta.orden)
        ).all()
    )


def serializar_carrera(carrera: Carrera) -> dict[str, Any]:
    return {
        "id": carrera.id,
        "slug": carrera.slug,
        "nombre": carrera.nombre,
        "descripcion_breve": carrera.descripcion,
        "color": carrera.color,
        "habilidades": list(carrera.habilidades),
        "proximos_pasos": list(carrera.proximos_pasos),
        "orden": carrera.orden,
        "activa": carrera.activa,
    }


def obtener_configuracion() -> dict[str, bool]:
    configuracion = bd.session.get(ConfiguracionCuestionario, 1)
    if configuracion is None:
        configuracion = ConfiguracionCuestionario(id=1)
        bd.session.add(configuracion)
        bd.session.commit()
    return {
        "preguntas_aleatorias": configuracion.preguntas_aleatorias,
        "opciones_aleatorias": configuracion.opciones_aleatorias,
    }


def actualizar_configuracion(cuerpo: Any) -> dict[str, bool]:
    if not isinstance(cuerpo, dict):
        raise ErrorAPI("cuerpo_invalido", "El cuerpo debe ser un objeto JSON.")
    permitidos = {"preguntas_aleatorias", "opciones_aleatorias"}
    if not cuerpo or set(cuerpo) - permitidos:
        raise ErrorAPI(
            "campos_no_permitidos",
            "La configuración contiene campos no permitidos.",
        )
    configuracion = bd.session.get(ConfiguracionCuestionario, 1)
    if configuracion is None:
        configuracion = ConfiguracionCuestionario(id=1)
        bd.session.add(configuracion)
    for campo in permitidos & set(cuerpo):
        if not isinstance(cuerpo[campo], bool):
            raise ErrorAPI(
                "configuracion_invalida",
                "Las opciones de orden deben ser valores booleanos.",
                detalles={"campo": campo},
            )
        setattr(configuracion, campo, cuerpo[campo])
    bd.session.commit()
    return obtener_configuracion()


def obtener_cuestionario() -> dict[str, Any]:
    preguntas = _preguntas_activas()
    ids_carreras = set(
        bd.session.scalars(select(Carrera.id).where(Carrera.activa.is_(True))).all()
    )
    version = preguntas[0].version if preguntas else "1.0"
    configuracion = obtener_configuracion()
    preguntas_serializadas = [
        {
            "id": pregunta.id,
            "clave": pregunta.clave,
            "texto": pregunta.texto,
            "categoria": pregunta.categoria,
            "orden": pregunta.orden,
            "opciones": [
                {
                    "id": opcion.id,
                    "clave": opcion.clave,
                    "texto": opcion.texto,
                    "orden": opcion.orden,
                }
                for opcion in pregunta.opciones
                if opcion.activa
                and any(regla.carrera_id in ids_carreras for regla in opcion.reglas)
            ],
        }
        for pregunta in preguntas
    ]
    if configuracion["opciones_aleatorias"]:
        for pregunta in preguntas_serializadas:
            random.shuffle(pregunta["opciones"])
    if configuracion["preguntas_aleatorias"]:
        random.shuffle(preguntas_serializadas)
    return {
        "version": version,
        "categorias": [dict(categoria) for categoria in CATEGORIAS],
        "total": len(preguntas),
        "preguntas": preguntas_serializadas,
    }


def obtener_conocimiento_completo() -> dict[str, Any]:
    preguntas = _preguntas_activas()
    ids_configuradas = {
        regla.carrera_id
        for pregunta in preguntas
        for opcion in pregunta.opciones
        if opcion.activa
        for regla in opcion.reglas
    }
    carreras = list(
        bd.session.scalars(
            select(Carrera)
            .where(Carrera.activa.is_(True), Carrera.id.in_(ids_configuradas))
            .order_by(Carrera.orden)
        ).all()
    )
    ids_carreras = {carrera.id for carrera in carreras}
    version = preguntas[0].version if preguntas else "1.0"
    return {
        "version": version,
        "carreras": [serializar_carrera(carrera) for carrera in carreras],
        "preguntas": [
            {
                "id": pregunta.id,
                "clave": pregunta.clave,
                "texto": pregunta.texto,
                "categoria": pregunta.categoria,
                "orden": pregunta.orden,
                "opciones": [
                    {
                        "id": opcion.id,
                        "clave": opcion.clave,
                        "texto": opcion.texto,
                        "orden": opcion.orden,
                        "activa": opcion.activa,
                        "reglas": [
                            {
                                "id": regla.id,
                                "carrera_id": regla.carrera_id,
                                "puntos": regla.puntos,
                                "razon": regla.razon,
                            }
                            for regla in opcion.reglas
                            if regla.carrera_id in ids_carreras
                        ],
                    }
                    for opcion in pregunta.opciones
                    if opcion.activa
                ],
            }
            for pregunta in preguntas
        ],
    }
