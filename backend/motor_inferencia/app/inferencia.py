from __future__ import annotations

from dataclasses import dataclass

from .dominio import (
    CarreraConocimiento as Carrera,
    OpcionConocimiento as Opcion,
    PreguntaConocimiento as Pregunta,
    ReglaConocimiento as Regla,
)


@dataclass(frozen=True)
class ReglaActivada:
    pregunta: Pregunta
    opcion: Opcion
    regla: Regla


@dataclass(frozen=True)
class ResultadoInferencia:
    carrera_recomendada: Carrera
    carreras_ordenadas: tuple[Carrera, ...]
    carreras_empatadas: tuple[Carrera, ...]
    puntajes: dict[int, int]
    puntajes_maximos: dict[int, int]
    reglas_activadas: tuple[ReglaActivada, ...]
    es_empate: bool
    explicacion: str


def calcular_afinidad(puntaje: int, puntaje_maximo: int) -> float:
    if puntaje_maximo <= 0:
        return 0.0
    return round((puntaje / puntaje_maximo) * 100, 1)


def ejecutar_inferencia(
    preguntas: list[Pregunta],
    opciones_elegidas: dict[int, Opcion],
    carreras: list[Carrera],
) -> ResultadoInferencia:
    """Aplica las reglas declarativas; no consulta ni modifica la base de datos."""
    puntajes = {carrera.id: 0 for carrera in carreras}
    puntajes_maximos = {carrera.id: 0 for carrera in carreras}
    reglas_activadas: list[ReglaActivada] = []

    for pregunta in preguntas:
        maximo_por_carrera = {carrera.id: 0 for carrera in carreras}
        for opcion in pregunta.opciones:
            if not opcion.activa:
                continue
            puntos_por_carrera: dict[int, int] = {}
            for regla in opcion.reglas:
                if regla.carrera_id not in puntajes:
                    continue
                puntos_por_carrera[regla.carrera_id] = (
                    puntos_por_carrera.get(regla.carrera_id, 0) + regla.puntos
                )
            for carrera_id, puntos in puntos_por_carrera.items():
                maximo_por_carrera[carrera_id] = max(
                    maximo_por_carrera[carrera_id], puntos
                )

        for carrera_id, maximo in maximo_por_carrera.items():
            puntajes_maximos[carrera_id] += maximo

        opcion_elegida = opciones_elegidas[pregunta.id]
        for regla in opcion_elegida.reglas:
            if regla.carrera_id not in puntajes:
                continue
            puntajes[regla.carrera_id] += regla.puntos
            reglas_activadas.append(
                ReglaActivada(
                    pregunta=pregunta,
                    opcion=opcion_elegida,
                    regla=regla,
                )
            )

    carreras_ordenadas = tuple(
        sorted(
            carreras,
            key=lambda carrera: (-puntajes[carrera.id], carrera.orden, carrera.slug),
        )
    )
    carrera_recomendada = carreras_ordenadas[0]
    puntaje_superior = puntajes[carrera_recomendada.id]
    carreras_empatadas = tuple(
        carrera
        for carrera in carreras_ordenadas
        if puntajes[carrera.id] == puntaje_superior
    )
    es_empate = len(carreras_empatadas) > 1

    evidencias_principales = sorted(
        (
            activacion
            for activacion in reglas_activadas
            if activacion.regla.carrera_id == carrera_recomendada.id
        ),
        key=lambda activacion: (
            -activacion.regla.puntos,
            activacion.pregunta.orden,
            activacion.regla.id,
        ),
    )
    razones = [activacion.regla.razon for activacion in evidencias_principales[:3]]

    if es_empate:
        nombres = ", ".join(carrera.nombre for carrera in carreras_empatadas)
        afinidad_compartida = calcular_afinidad(
            puntaje_superior, puntajes_maximos[carrera_recomendada.id]
        )
        introduccion = (
            f"Se registró un empate de {puntaje_superior} puntos entre {nombres}, "
            f"con una afinidad compartida de {afinidad_compartida} %. "
            f"El orden estable de la base de conocimiento presenta "
            f"{carrera_recomendada.nombre} como recomendación principal."
        )
    elif len(carreras_ordenadas) == 1:
        introduccion = (
            f"{carrera_recomendada.nombre} obtuvo {puntaje_superior} de "
            f"{puntajes_maximos[carrera_recomendada.id]} puntos posibles."
        )
    else:
        segunda_carrera = carreras_ordenadas[1]
        diferencia = puntaje_superior - puntajes[segunda_carrera.id]
        if diferencia == 3:
            introduccion = (
                f"El resultado muestra un perfil mixto: {carrera_recomendada.nombre} "
                f"obtuvo {puntaje_superior} puntos y supera por 3 puntos a "
                f"{segunda_carrera.nombre}."
            )
        else:
            introduccion = (
                f"{carrera_recomendada.nombre} obtuvo el mayor puntaje, con "
                f"{puntaje_superior} de {puntajes_maximos[carrera_recomendada.id]} "
                "puntos posibles."
            )

    if razones:
        explicacion = f"{introduccion} Las evidencias principales son: " + "; ".join(
            razones
        )
    else:
        explicacion = introduccion

    return ResultadoInferencia(
        carrera_recomendada=carrera_recomendada,
        carreras_ordenadas=carreras_ordenadas,
        carreras_empatadas=carreras_empatadas,
        puntajes=puntajes,
        puntajes_maximos=puntajes_maximos,
        reglas_activadas=tuple(reglas_activadas),
        es_empate=es_empate,
        explicacion=explicacion,
    )
