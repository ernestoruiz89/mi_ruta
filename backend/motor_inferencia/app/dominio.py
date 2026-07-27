from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .errores import ErrorAPI


@dataclass(frozen=True)
class CarreraConocimiento:
    id: int
    slug: str
    nombre: str
    descripcion: str
    color: str
    habilidades: tuple[str, ...]
    proximos_pasos: tuple[str, ...]
    orden: int
    activa: bool = True


@dataclass(frozen=True)
class ReglaConocimiento:
    id: int
    carrera_id: int
    puntos: int
    razon: str


@dataclass(frozen=True)
class OpcionConocimiento:
    id: int
    clave: str
    texto: str
    orden: int
    activa: bool
    reglas: tuple[ReglaConocimiento, ...]


@dataclass(frozen=True)
class PreguntaConocimiento:
    id: int
    clave: str
    texto: str
    categoria: str
    orden: int
    version: str
    activa: bool
    opciones: tuple[OpcionConocimiento, ...]


@dataclass(frozen=True)
class BaseConocimiento:
    version: str
    carreras: tuple[CarreraConocimiento, ...]
    preguntas: tuple[PreguntaConocimiento, ...]


def construir_base_conocimiento(datos: Any) -> BaseConocimiento:
    try:
        version = str(datos["version"])
        carreras = tuple(
            CarreraConocimiento(
                id=int(carrera["id"]),
                slug=str(carrera["slug"]),
                nombre=str(carrera["nombre"]),
                descripcion=str(carrera["descripcion_breve"]),
                color=str(carrera["color"]),
                habilidades=tuple(str(valor) for valor in carrera.get("habilidades", [])),
                proximos_pasos=tuple(str(valor) for valor in carrera.get("proximos_pasos", [])),
                orden=int(carrera["orden"]),
                activa=bool(carrera.get("activa", True)),
            )
            for carrera in datos["carreras"]
        )
        preguntas = tuple(
            PreguntaConocimiento(
                id=int(pregunta["id"]),
                clave=str(pregunta["clave"]),
                texto=str(pregunta["texto"]),
                categoria=str(pregunta["categoria"]),
                orden=int(pregunta["orden"]),
                version=version,
                activa=True,
                opciones=tuple(
                    OpcionConocimiento(
                        id=int(opcion["id"]),
                        clave=str(opcion["clave"]),
                        texto=str(opcion["texto"]),
                        orden=int(opcion["orden"]),
                        activa=bool(opcion.get("activa", True)),
                        reglas=tuple(
                            ReglaConocimiento(
                                id=int(regla["id"]),
                                carrera_id=int(regla["carrera_id"]),
                                puntos=int(regla["puntos"]),
                                razon=str(regla["razon"]),
                            )
                            for regla in opcion.get("reglas", [])
                        ),
                    )
                    for opcion in pregunta["opciones"]
                ),
            )
            for pregunta in datos["preguntas"]
        )
    except (KeyError, TypeError, ValueError) as error:
        raise ErrorAPI(
            "base_conocimiento_invalida",
            "La base de conocimiento devolvió una estructura inválida.",
            estado_http=503,
        ) from error
    if not version or not carreras or not preguntas:
        raise ErrorAPI(
            "base_conocimiento_no_disponible",
            "La base de conocimiento no contiene una configuración activa completa.",
            estado_http=503,
        )
    return BaseConocimiento(version=version, carreras=carreras, preguntas=preguntas)
