from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from .errores import ErrorAPI
from .extensiones import bd
from .cliente_conocimiento import obtener_base_conocimiento, solicitar_conocimiento
from .dominio import CarreraConocimiento, OpcionConocimiento, PreguntaConocimiento
from .inferencia import calcular_afinidad, ejecutar_inferencia
from .modelos import (
    Estudiante,
    Evaluacion,
    Evidencia,
    PuntajeEvaluacion,
    Respuesta,
    Usuario,
)
from .validacion import validar_cuerpo_evaluacion


AVISO_ORIENTATIVO = (
    "Este resultado es una orientación académica basada en las respuestas proporcionadas. "
    "No constituye un diagnóstico vocacional ni sustituye el acompañamiento de una persona "
    "profesional en orientación."
)

CATEGORIAS = (
    {
        "clave": "intereses",
        "nombre": "Intereses",
        "descripcion": "Actividades y problemas que despiertan tu curiosidad.",
    },
    {
        "clave": "habilidades",
        "nombre": "Habilidades",
        "descripcion": "Formas de razonar, crear, investigar y resolver.",
    },
    {
        "clave": "materias",
        "nombre": "Materias favoritas",
        "descripcion": "Áreas académicas que disfrutas estudiar.",
    },
)


def fecha_iso(fecha: datetime | None) -> str | None:
    if fecha is None:
        return None
    if fecha.tzinfo is None:
        fecha = fecha.replace(tzinfo=timezone.utc)
    return fecha.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def _instantanea_carrera(carrera: CarreraConocimiento) -> dict[str, Any]:
    return {
        "carrera_slug": carrera.slug,
        "carrera_nombre": carrera.nombre,
        "carrera_descripcion": carrera.descripcion,
        "carrera_color": carrera.color,
        "habilidades": list(carrera.habilidades),
        "proximos_pasos": list(carrera.proximos_pasos),
    }


def obtener_preguntas_activas() -> list[PreguntaConocimiento]:
    return list(obtener_base_conocimiento().preguntas)


def obtener_cuestionario() -> dict[str, Any]:
    return solicitar_conocimiento("interno/cuestionario")


def _generar_codigo_unico() -> str:
    for _intento in range(10):
        codigo = f"RUTA-{uuid.uuid4().hex[:12].upper()}"
        existe = bd.session.scalar(
            select(Evaluacion.id).where(Evaluacion.codigo == codigo)
        )
        if existe is None:
            return codigo
    raise ErrorAPI(
        "codigo_no_disponible",
        "No fue posible generar un código único para la evaluación.",
        estado_http=503,
    )


def crear_evaluacion(cuerpo: Any, usuario: Usuario) -> Evaluacion:
    base_conocimiento = obtener_base_conocimiento()
    preguntas = list(base_conocimiento.preguntas)
    if not preguntas:
        raise ErrorAPI(
            "cuestionario_no_disponible",
            "No hay un cuestionario activo disponible.",
            estado_http=503,
        )
    datos_estudiante, opciones_elegidas = validar_cuerpo_evaluacion(
        cuerpo, preguntas
    )
    datos_estudiante["nombre_completo"] = usuario.nombre_completo
    datos_estudiante["correo"] = usuario.correo

    carreras = list(base_conocimiento.carreras)
    if not carreras:
        raise ErrorAPI(
            "base_conocimiento_no_disponible",
            "No hay carreras activas en la base de conocimiento.",
            estado_http=503,
        )

    resultado = ejecutar_inferencia(preguntas, opciones_elegidas, carreras)

    try:
        estudiante = Estudiante(**datos_estudiante)
        bd.session.add(estudiante)
        bd.session.flush()

        evaluacion = Evaluacion(
            codigo=_generar_codigo_unico(),
            estudiante=estudiante,
            usuario=usuario,
            carrera_origen_recomendada_id=resultado.carrera_recomendada.id,
            version_cuestionario=preguntas[0].version,
            estado="completada",
            es_empate=resultado.es_empate,
            explicacion=resultado.explicacion,
            aviso=AVISO_ORIENTATIVO,
        )
        bd.session.add(evaluacion)
        bd.session.flush()

        respuestas_por_pregunta: dict[int, Respuesta] = {}
        for pregunta in preguntas:
            opcion = opciones_elegidas[pregunta.id]
            respuesta = Respuesta(
                evaluacion=evaluacion,
                pregunta_origen_id=pregunta.id,
                opcion_origen_id=opcion.id,
                texto_pregunta=pregunta.texto,
                texto_opcion=opcion.texto,
                categoria=pregunta.categoria,
            )
            bd.session.add(respuesta)
            respuestas_por_pregunta[pregunta.id] = respuesta
        bd.session.flush()

        puntaje_superior = resultado.puntajes[resultado.carrera_recomendada.id]
        for posicion, carrera in enumerate(resultado.carreras_ordenadas, start=1):
            puntaje = resultado.puntajes[carrera.id]
            puntaje_maximo = resultado.puntajes_maximos[carrera.id]
            bd.session.add(
                PuntajeEvaluacion(
                    evaluacion=evaluacion,
                    carrera_origen_id=carrera.id,
                    puntaje=puntaje,
                    puntaje_maximo=puntaje_maximo,
                    afinidad=calcular_afinidad(puntaje, puntaje_maximo),
                    posicion=posicion,
                    es_superior=puntaje == puntaje_superior,
                    **_instantanea_carrera(carrera),
                )
            )

        for activacion in resultado.reglas_activadas:
            bd.session.add(
                Evidencia(
                    evaluacion=evaluacion,
                    respuesta=respuestas_por_pregunta[activacion.pregunta.id],
                    regla_origen_id=activacion.regla.id,
                    carrera_origen_id=activacion.regla.carrera_id,
                    puntos=activacion.regla.puntos,
                    razon=activacion.regla.razon,
                    texto_pregunta=activacion.pregunta.texto,
                    texto_opcion=activacion.opcion.texto,
                    categoria=activacion.pregunta.categoria,
                    orden_pregunta=activacion.pregunta.orden,
                )
            )

        bd.session.commit()
        return obtener_evaluacion_por_codigo(evaluacion.codigo)
    except ErrorAPI:
        bd.session.rollback()
        raise
    except Exception:
        bd.session.rollback()
        raise


def obtener_evaluacion_por_codigo(codigo: str) -> Evaluacion:
    consulta = (
        select(Evaluacion)
        .where(Evaluacion.codigo == codigo)
        .options(
            selectinload(Evaluacion.estudiante),
            selectinload(Evaluacion.usuario),
            selectinload(Evaluacion.puntajes),
            selectinload(Evaluacion.evidencias),
        )
    )
    evaluacion = bd.session.scalar(consulta)
    if evaluacion is None:
        raise ErrorAPI(
            "evaluacion_no_encontrada",
            "No existe una evaluación con el código indicado.",
            estado_http=404,
            detalles={"codigo": codigo},
        )
    return evaluacion


def verificar_acceso_evaluacion(evaluacion: Evaluacion, usuario: Usuario) -> None:
    if usuario.rol == "administrador":
        return
    if evaluacion.usuario_id != usuario.id:
        raise ErrorAPI(
            "evaluacion_no_encontrada",
            "No existe una evaluación disponible con el código indicado.",
            estado_http=404,
        )


def _carrera_desde_puntaje(puntaje: PuntajeEvaluacion) -> dict[str, Any]:
    return {
        "slug": puntaje.carrera_slug,
        "nombre": puntaje.carrera_nombre,
        "descripcion_breve": puntaje.carrera_descripcion,
        "color": puntaje.carrera_color,
        "habilidades": list(puntaje.habilidades),
        "proximos_pasos": list(puntaje.proximos_pasos),
    }


def serializar_evaluacion(evaluacion: Evaluacion) -> dict[str, Any]:
    puntajes = sorted(evaluacion.puntajes, key=lambda elemento: elemento.posicion)
    if not puntajes:
        raise ErrorAPI(
            "evaluacion_incompleta",
            "La evaluación no contiene los puntajes necesarios para mostrar el resultado.",
            estado_http=409,
            detalles={"codigo": evaluacion.codigo},
        )
    recomendado = puntajes[0]
    puntajes_por_carrera = {
        puntaje.carrera_origen_id: puntaje for puntaje in puntajes
    }
    ids_carreras_superiores = {
        puntaje.carrera_origen_id for puntaje in puntajes if puntaje.es_superior
    }
    evidencias = sorted(
        (
            evidencia
            for evidencia in evaluacion.evidencias
            if evidencia.carrera_origen_id in ids_carreras_superiores
        ),
        key=lambda evidencia: (
            -evidencia.puntos,
            evidencia.orden_pregunta,
            evidencia.id,
        ),
    )
    carreras_empatadas = [
        _carrera_desde_puntaje(puntaje)
        for puntaje in puntajes
        if puntaje.es_superior
    ]

    return {
        "codigo": evaluacion.codigo,
        "fecha_creacion": fecha_iso(evaluacion.fecha_creacion),
        "estudiante": {
            "nombre_completo": evaluacion.estudiante.nombre_completo,
        },
        "recomendacion": {
            "carrera": _carrera_desde_puntaje(recomendado),
            "afinidad": recomendado.afinidad,
            "puntos": recomendado.puntaje,
            "puntos_maximos": recomendado.puntaje_maximo,
            "explicacion": evaluacion.explicacion,
            "evidencias": [
                {
                    "categoria": evidencia.categoria,
                    "pregunta": evidencia.texto_pregunta,
                    "opcion": evidencia.texto_opcion,
                    "puntos": evidencia.puntos,
                    "razon": evidencia.razon,
                    "carrera": {
                        "slug": puntajes_por_carrera[evidencia.carrera_origen_id].carrera_slug,
                        "nombre": puntajes_por_carrera[evidencia.carrera_origen_id].carrera_nombre,
                    },
                }
                for evidencia in evidencias
            ],
        },
        "clasificacion": [
            {
                "posicion": puntaje.posicion,
                "carrera": _carrera_desde_puntaje(puntaje),
                "puntos": puntaje.puntaje,
                "puntos_maximos": puntaje.puntaje_maximo,
                "afinidad": puntaje.afinidad,
                "es_superior": puntaje.es_superior,
            }
            for puntaje in puntajes
        ],
        "es_empate": evaluacion.es_empate,
        "carreras_empatadas": carreras_empatadas if evaluacion.es_empate else [],
        "aviso": evaluacion.aviso,
    }


def listar_evaluaciones(
    pagina: int, por_pagina: int, usuario: Usuario
) -> dict[str, Any]:
    consulta = (
        select(Evaluacion)
        .where(Evaluacion.puntajes.any())
        .options(
            selectinload(Evaluacion.estudiante),
            selectinload(Evaluacion.puntajes),
        )
        .order_by(Evaluacion.fecha_creacion.desc(), Evaluacion.id.desc())
    )
    if usuario.rol != "administrador":
        consulta = consulta.where(Evaluacion.usuario_id == usuario.id)
    paginacion = bd.paginate(
        consulta,
        page=pagina,
        per_page=por_pagina,
        max_per_page=50,
        error_out=False,
    )

    elementos = []
    for evaluacion in paginacion.items:
        recomendado = min(
            evaluacion.puntajes, key=lambda elemento: elemento.posicion
        )
        elementos.append(
            {
                "codigo": evaluacion.codigo,
                "fecha_creacion": fecha_iso(evaluacion.fecha_creacion),
                "estudiante": {
                    "nombre_completo": evaluacion.estudiante.nombre_completo
                },
                "recomendacion": {
                    "carrera": _carrera_desde_puntaje(recomendado),
                    "afinidad": recomendado.afinidad,
                    "puntos": recomendado.puntaje,
                },
                "es_empate": evaluacion.es_empate,
            }
        )

    return {
        "elementos": elementos,
        "paginacion": {
            "pagina": paginacion.page,
            "por_pagina": paginacion.per_page,
            "total": paginacion.total,
            "paginas": paginacion.pages,
            "tiene_siguiente": paginacion.has_next,
            "tiene_anterior": paginacion.has_prev,
        },
    }


def listar_evaluaciones_publicas(pagina: int, por_pagina: int) -> dict[str, Any]:
    consulta = (
        select(Evaluacion)
        .where(Evaluacion.puntajes.any())
        .options(selectinload(Evaluacion.puntajes))
        .order_by(Evaluacion.fecha_creacion.desc(), Evaluacion.id.desc())
    )
    paginacion = bd.paginate(
        consulta,
        page=pagina,
        per_page=por_pagina,
        max_per_page=50,
        error_out=False,
    )

    elementos = []
    for evaluacion in paginacion.items:
        recomendado = min(
            evaluacion.puntajes, key=lambda elemento: elemento.posicion
        )
        elementos.append(
            {
                "fecha_creacion": fecha_iso(evaluacion.fecha_creacion),
                "recomendacion": {
                    "carrera": _carrera_desde_puntaje(recomendado),
                    "afinidad": recomendado.afinidad,
                },
                "es_empate": evaluacion.es_empate,
            }
        )

    return {
        "elementos": elementos,
        "paginacion": {
            "pagina": paginacion.page,
            "por_pagina": paginacion.per_page,
            "total": paginacion.total,
            "paginas": paginacion.pages,
            "tiene_siguiente": paginacion.has_next,
            "tiene_anterior": paginacion.has_prev,
        },
    }


def obtener_estadisticas(usuario: Usuario | None = None) -> dict[str, Any]:
    filtro_usuario = (
        []
        if usuario is None or usuario.rol == "administrador"
        else [Evaluacion.usuario_id == usuario.id]
    )
    total = bd.session.scalar(
        select(func.count(Evaluacion.id)).where(
            Evaluacion.puntajes.any(), *filtro_usuario
        )
    ) or 0
    afinidad_promedio = bd.session.scalar(
        select(func.avg(PuntajeEvaluacion.afinidad))
        .join(Evaluacion)
        .where(PuntajeEvaluacion.posicion == 1, *filtro_usuario)
    )
    ultima_fecha = bd.session.scalar(
        select(func.max(Evaluacion.fecha_creacion)).where(
            Evaluacion.puntajes.any(), *filtro_usuario
        )
    )
    conteos = dict(
        bd.session.execute(
            select(
                PuntajeEvaluacion.carrera_origen_id,
                func.count(PuntajeEvaluacion.id),
            )
            .join(Evaluacion)
            .where(PuntajeEvaluacion.es_superior.is_(True), *filtro_usuario)
            .group_by(PuntajeEvaluacion.carrera_origen_id)
        ).all()
    )
    puntajes_guardados = list(
        bd.session.scalars(
            select(PuntajeEvaluacion)
            .join(Evaluacion)
            .where(*filtro_usuario)
            .order_by(Evaluacion.fecha_creacion.desc(), PuntajeEvaluacion.posicion)
        ).all()
    )
    carreras: dict[int, PuntajeEvaluacion] = {}
    for puntaje in puntajes_guardados:
        carreras.setdefault(puntaje.carrera_origen_id, puntaje)

    por_carrera = []
    for carrera_id, puntaje in carreras.items():
        cantidad = int(conteos.get(carrera_id, 0))
        por_carrera.append(
            {
                "carrera": _carrera_desde_puntaje(puntaje),
                "cantidad": cantidad,
                "porcentaje": round((cantidad / total) * 100, 1) if total else 0.0,
            }
        )

    return {
        "total_evaluaciones": int(total),
        "afinidad_promedio": round(float(afinidad_promedio or 0), 1),
        "ultima_fecha": fecha_iso(ultima_fecha),
        "por_carrera": por_carrera,
    }
