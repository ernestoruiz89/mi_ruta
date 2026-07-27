from __future__ import annotations

import re
import unicodedata
import uuid
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from .errores import ErrorAPI
from .extensiones import bd
from .modelos import Carrera, Opcion, Pregunta, Regla


CATEGORIAS_VALIDAS = {"intereses", "habilidades", "materias"}
PATRON_COLOR = re.compile(r"^#[0-9A-Fa-f]{6}$")


def _texto(
    datos: dict[str, Any], campo: str, minimo: int, maximo: int
) -> str:
    valor = datos.get(campo)
    texto = " ".join(valor.split()) if isinstance(valor, str) else ""
    if not minimo <= len(texto) <= maximo:
        raise ErrorAPI(
            f"{campo}_invalido",
            f"El campo {campo} debe tener entre {minimo} y {maximo} caracteres.",
            detalles={"campo": campo},
        )
    return texto


def _lista_textos(datos: dict[str, Any], campo: str) -> list[str]:
    valor = datos.get(campo)
    if not isinstance(valor, list):
        raise ErrorAPI(
            f"{campo}_invalido",
            f"El campo {campo} debe ser una lista.",
            detalles={"campo": campo},
        )
    elementos = [" ".join(str(elemento).split()) for elemento in valor]
    elementos = [elemento for elemento in elementos if elemento]
    if not 1 <= len(elementos) <= 12 or any(len(elemento) > 180 for elemento in elementos):
        raise ErrorAPI(
            f"{campo}_invalido",
            f"El campo {campo} debe contener entre 1 y 12 textos válidos.",
            detalles={"campo": campo},
        )
    return elementos


def _crear_slug(texto: str) -> str:
    normalizado = unicodedata.normalize("NFKD", texto)
    sin_acentos = "".join(
        caracter for caracter in normalizado if not unicodedata.combining(caracter)
    )
    base = re.sub(r"[^a-z0-9]+", "-", sin_acentos.lower()).strip("-")
    return (base[:48].strip("-") or "elemento") + "-" + uuid.uuid4().hex[:8]


def _version_nueva() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S%f")


def actualizar_version_cuestionario() -> str:
    version = _version_nueva()
    preguntas = bd.session.scalars(select(Pregunta)).all()
    for pregunta in preguntas:
        pregunta.version = version
    return version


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


def listar_carreras_administracion() -> list[dict[str, Any]]:
    carreras = bd.session.scalars(select(Carrera).order_by(Carrera.orden)).all()
    return [serializar_carrera(carrera) for carrera in carreras]


def crear_carrera(cuerpo: Any) -> Carrera:
    if not isinstance(cuerpo, dict):
        raise ErrorAPI("cuerpo_invalido", "El cuerpo debe ser un objeto JSON.")
    nombre = _texto(cuerpo, "nombre", 2, 120)
    if bd.session.scalar(select(Carrera.id).where(func.lower(Carrera.nombre) == nombre.lower())):
        raise ErrorAPI("carrera_duplicada", "Ya existe una carrera con ese nombre.", estado_http=409)
    descripcion = _texto(cuerpo, "descripcion_breve", 10, 1000)
    color = cuerpo.get("color", "#2563EB")
    if not isinstance(color, str) or not PATRON_COLOR.fullmatch(color):
        raise ErrorAPI("color_invalido", "El color debe usar el formato hexadecimal #RRGGBB.")
    habilidades = _lista_textos(cuerpo, "habilidades")
    proximos_pasos = _lista_textos(cuerpo, "proximos_pasos")
    orden = (bd.session.scalar(select(func.max(Carrera.orden))) or 0) + 1
    carrera = Carrera(
        slug=_crear_slug(nombre),
        nombre=nombre,
        descripcion=descripcion,
        color=color.upper(),
        habilidades=habilidades,
        proximos_pasos=proximos_pasos,
        orden=orden,
        activa=True,
    )
    bd.session.add(carrera)
    actualizar_version_cuestionario()
    bd.session.commit()
    return carrera


def actualizar_carrera(carrera_id: int, cuerpo: Any) -> Carrera:
    if not isinstance(cuerpo, dict):
        raise ErrorAPI("cuerpo_invalido", "El cuerpo debe ser un objeto JSON.")
    carrera = bd.session.get(Carrera, carrera_id)
    if carrera is None:
        raise ErrorAPI("carrera_no_encontrada", "La carrera no existe.", estado_http=404)
    permitidos = {"nombre", "descripcion_breve", "color", "habilidades", "proximos_pasos", "activa"}
    if not cuerpo or set(cuerpo) - permitidos:
        raise ErrorAPI("campos_no_permitidos", "La actualización contiene campos no permitidos.")
    if "nombre" in cuerpo:
        nombre = _texto(cuerpo, "nombre", 2, 120)
        duplicada = bd.session.scalar(
            select(Carrera.id).where(func.lower(Carrera.nombre) == nombre.lower(), Carrera.id != carrera.id)
        )
        if duplicada:
            raise ErrorAPI("carrera_duplicada", "Ya existe una carrera con ese nombre.", estado_http=409)
        carrera.nombre = nombre
    if "descripcion_breve" in cuerpo:
        carrera.descripcion = _texto(cuerpo, "descripcion_breve", 10, 1000)
    if "color" in cuerpo:
        color = cuerpo["color"]
        if not isinstance(color, str) or not PATRON_COLOR.fullmatch(color):
            raise ErrorAPI("color_invalido", "El color debe usar el formato hexadecimal #RRGGBB.")
        carrera.color = color.upper()
    if "habilidades" in cuerpo:
        carrera.habilidades = _lista_textos(cuerpo, "habilidades")
    if "proximos_pasos" in cuerpo:
        carrera.proximos_pasos = _lista_textos(cuerpo, "proximos_pasos")
    if "activa" in cuerpo:
        if not isinstance(cuerpo["activa"], bool):
            raise ErrorAPI("estado_invalido", "El estado activo debe ser booleano.")
        carrera.activa = cuerpo["activa"]
        if not carrera.activa:
            opciones = bd.session.scalars(
                select(Opcion).join(Regla).where(Regla.carrera_id == carrera.id)
            ).all()
            for opcion in opciones:
                opcion.activa = False
    actualizar_version_cuestionario()
    bd.session.commit()
    return carrera


def serializar_pregunta_administracion(pregunta: Pregunta) -> dict[str, Any]:
    return {
        "id": pregunta.id,
        "clave": pregunta.clave,
        "texto": pregunta.texto,
        "categoria": pregunta.categoria,
        "orden": pregunta.orden,
        "version": pregunta.version,
        "activa": pregunta.activa,
        "opciones": [
            {
                "id": opcion.id,
                "texto": opcion.texto,
                "orden": opcion.orden,
                "activa": opcion.activa,
                "carrera_id": opcion.reglas[0].carrera_id if opcion.reglas else None,
                "puntos": opcion.reglas[0].puntos if opcion.reglas else 0,
                "razon": opcion.reglas[0].razon if opcion.reglas else "",
            }
            for opcion in sorted(pregunta.opciones, key=lambda elemento: elemento.orden)
        ],
    }


def listar_preguntas_administracion() -> list[dict[str, Any]]:
    preguntas = bd.session.scalars(
        select(Pregunta)
        .options(selectinload(Pregunta.opciones).selectinload(Opcion.reglas))
        .order_by(Pregunta.orden)
    ).all()
    return [serializar_pregunta_administracion(pregunta) for pregunta in preguntas]


def _validar_opciones(cuerpo: dict[str, Any]) -> list[dict[str, Any]]:
    opciones = cuerpo.get("opciones")
    if not isinstance(opciones, list) or len(opciones) < 2:
        raise ErrorAPI("opciones_invalidas", "Una pregunta debe tener al menos dos opciones.")
    normalizadas: list[dict[str, Any]] = []
    carreras_usadas: set[int] = set()
    for indice, opcion in enumerate(opciones):
        if not isinstance(opcion, dict):
            raise ErrorAPI("opcion_invalida", "Cada opción debe ser un objeto.")
        carrera_id = opcion.get("carrera_id")
        carrera = bd.session.get(Carrera, carrera_id) if isinstance(carrera_id, int) else None
        if carrera is None or not carrera.activa:
            raise ErrorAPI("carrera_invalida", "Cada opción debe asociarse con una carrera activa.")
        if carrera.id in carreras_usadas:
            raise ErrorAPI("carrera_duplicada", "Una pregunta no puede repetir la misma carrera.")
        carreras_usadas.add(carrera.id)
        texto = _texto(opcion, "texto", 2, 300)
        razon = _texto(opcion, "razon", 5, 500)
        puntos = opcion.get("puntos", 3)
        if isinstance(puntos, bool) or not isinstance(puntos, int) or not 1 <= puntos <= 100:
            raise ErrorAPI("puntos_invalidos", "Los puntos deben ser un entero entre 1 y 100.")
        normalizadas.append(
            {
                "id": opcion.get("id"),
                "texto": texto,
                "carrera": carrera,
                "puntos": puntos,
                "razon": razon,
                "orden": indice + 1,
            }
        )
    return normalizadas


def crear_pregunta(cuerpo: Any) -> Pregunta:
    if not isinstance(cuerpo, dict):
        raise ErrorAPI("cuerpo_invalido", "El cuerpo debe ser un objeto JSON.")
    texto = _texto(cuerpo, "texto", 5, 300)
    categoria = cuerpo.get("categoria")
    if categoria not in CATEGORIAS_VALIDAS:
        raise ErrorAPI("categoria_invalida", "La categoría indicada no es válida.")
    opciones = _validar_opciones(cuerpo)
    orden = (bd.session.scalar(select(func.max(Pregunta.orden))) or 0) + 1
    pregunta = Pregunta(
        clave=_crear_slug(texto),
        texto=texto,
        categoria=categoria,
        orden=orden,
        version=_version_nueva(),
        activa=True,
    )
    bd.session.add(pregunta)
    bd.session.flush()
    for datos in opciones:
        opcion = Opcion(
            pregunta=pregunta,
            clave=_crear_slug(datos["texto"]),
            texto=datos["texto"],
            orden=datos["orden"],
            activa=True,
        )
        bd.session.add(opcion)
        bd.session.flush()
        bd.session.add(
            Regla(
                opcion=opcion,
                carrera=datos["carrera"],
                puntos=datos["puntos"],
                razon=datos["razon"],
            )
        )
    actualizar_version_cuestionario()
    bd.session.commit()
    return pregunta


def actualizar_pregunta(pregunta_id: int, cuerpo: Any) -> Pregunta:
    if not isinstance(cuerpo, dict):
        raise ErrorAPI("cuerpo_invalido", "El cuerpo debe ser un objeto JSON.")
    pregunta = bd.session.scalar(
        select(Pregunta)
        .where(Pregunta.id == pregunta_id)
        .options(selectinload(Pregunta.opciones).selectinload(Opcion.reglas))
    )
    if pregunta is None:
        raise ErrorAPI("pregunta_no_encontrada", "La pregunta no existe.", estado_http=404)
    if "texto" in cuerpo:
        pregunta.texto = _texto(cuerpo, "texto", 5, 300)
    if "categoria" in cuerpo:
        if cuerpo["categoria"] not in CATEGORIAS_VALIDAS:
            raise ErrorAPI("categoria_invalida", "La categoría indicada no es válida.")
        pregunta.categoria = cuerpo["categoria"]
    if "activa" in cuerpo:
        if not isinstance(cuerpo["activa"], bool):
            raise ErrorAPI("estado_invalido", "El estado activo debe ser booleano.")
        pregunta.activa = cuerpo["activa"]
    if "opciones" in cuerpo:
        opciones = _validar_opciones(cuerpo)
        opciones_por_id = {opcion.id: opcion for opcion in pregunta.opciones}
        orden_temporal = max(
            (opcion.orden for opcion in pregunta.opciones), default=0
        ) + 1000
        for indice, opcion in enumerate(pregunta.opciones):
            opcion.activa = False
            opcion.orden = orden_temporal + indice
        bd.session.flush()
        for datos in opciones:
            opcion_id = datos["id"]
            opcion = opciones_por_id.get(opcion_id) if isinstance(opcion_id, int) else None
            if opcion is None:
                opcion = Opcion(pregunta=pregunta, clave=_crear_slug(datos["texto"]))
                bd.session.add(opcion)
            opcion.texto = datos["texto"]
            opcion.orden = datos["orden"]
            opcion.activa = True
            reglas_existentes = list(opcion.reglas)
            regla = next(
                (elemento for elemento in reglas_existentes if elemento.carrera_id == datos["carrera"].id),
                None,
            )
            if regla is None:
                regla = Regla(opcion=opcion, carrera=datos["carrera"])
                bd.session.add(regla)
            regla.puntos = datos["puntos"]
            regla.razon = datos["razon"]
            for obsoleta in reglas_existentes:
                if obsoleta is not regla:
                    bd.session.delete(obsoleta)
    actualizar_version_cuestionario()
    bd.session.commit()
    return pregunta


def desactivar_pregunta(pregunta_id: int) -> Pregunta:
    pregunta = bd.session.get(Pregunta, pregunta_id)
    if pregunta is None:
        raise ErrorAPI("pregunta_no_encontrada", "La pregunta no existe.", estado_http=404)
    pregunta.activa = False
    actualizar_version_cuestionario()
    bd.session.commit()
    return pregunta
