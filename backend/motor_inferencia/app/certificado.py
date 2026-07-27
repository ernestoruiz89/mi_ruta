from __future__ import annotations

from datetime import datetime
from io import BytesIO
from typing import Any

from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas


AZUL = HexColor("#172554")
AZUL_CLARO = HexColor("#2563EB")
VERDE = HexColor("#0F766E")
GRIS = HexColor("#475569")
GRIS_CLARO = HexColor("#E2E8F0")
FONDO = HexColor("#F8FAFC")


def _dividir_palabra(
    palabra: str, fuente: str, tamano: float, ancho_maximo: float
) -> list[str]:
    fragmentos: list[str] = []
    fragmento_actual = ""
    for caracter in palabra:
        candidato = f"{fragmento_actual}{caracter}"
        if (
            fragmento_actual
            and stringWidth(candidato, fuente, tamano) > ancho_maximo
        ):
            fragmentos.append(fragmento_actual)
            fragmento_actual = caracter
        else:
            fragmento_actual = candidato
    if fragmento_actual:
        fragmentos.append(fragmento_actual)
    return fragmentos


def _dividir_lineas(
    texto: str, fuente: str, tamano: float, ancho_maximo: float
) -> list[str]:
    palabras = texto.split()
    if not palabras:
        return []
    lineas: list[str] = []
    linea_actual = ""
    for palabra in palabras:
        if stringWidth(palabra, fuente, tamano) > ancho_maximo:
            if linea_actual:
                lineas.append(linea_actual)
                linea_actual = ""
            fragmentos = _dividir_palabra(
                palabra, fuente, tamano, ancho_maximo
            )
            lineas.extend(fragmentos[:-1])
            linea_actual = fragmentos[-1]
            continue

        candidata = palabra if not linea_actual else f"{linea_actual} {palabra}"
        if stringWidth(candidata, fuente, tamano) <= ancho_maximo:
            linea_actual = candidata
        else:
            lineas.append(linea_actual)
            linea_actual = palabra
    if linea_actual:
        lineas.append(linea_actual)
    return lineas


def _dibujar_parrafo(
    lienzo: canvas.Canvas,
    texto: str,
    x: float,
    y: float,
    ancho: float,
    fuente: str,
    tamano: float,
    interlineado: float,
    color=GRIS,
    maximo_lineas: int | None = None,
) -> float:
    lineas = _dividir_lineas(texto, fuente, tamano, ancho)
    if maximo_lineas is not None and len(lineas) > maximo_lineas:
        lineas = lineas[:maximo_lineas]
        ultima = lineas[-1]
        while ultima and stringWidth(f"{ultima}…", fuente, tamano) > ancho:
            ultima = ultima[:-1]
        lineas[-1] = f"{ultima.rstrip()}…"
    lienzo.setFont(fuente, tamano)
    lienzo.setFillColor(color)
    for linea in lineas:
        lienzo.drawString(x, y, linea)
        y -= interlineado
    return y


def _fecha_legible(fecha_iso: str) -> str:
    try:
        fecha = datetime.fromisoformat(fecha_iso.replace("Z", "+00:00"))
        return fecha.strftime("%d/%m/%Y")
    except (TypeError, ValueError):
        return fecha_iso[:10]


def _seleccionar_evidencias(
    recomendacion: dict[str, Any], es_empate: bool
) -> list[dict[str, Any]]:
    evidencias = recomendacion.get("evidencias", [])
    if not es_empate:
        return evidencias[:3]

    seleccionadas: list[dict[str, Any]] = []
    carreras_incluidas: set[str] = set()
    for evidencia in evidencias:
        slug = evidencia.get("carrera", {}).get("slug")
        if slug and slug not in carreras_incluidas:
            seleccionadas.append(evidencia)
            carreras_incluidas.add(slug)
    return seleccionadas[:3] or evidencias[:3]


def generar_certificado(datos: dict[str, Any]) -> bytes:
    """Genera en memoria un certificado reproducible de una sola página."""
    memoria = BytesIO()
    ancho_pagina, alto_pagina = A4
    lienzo = canvas.Canvas(memoria, pagesize=A4, pageCompression=1)
    lienzo.setTitle("Certificado de orientación académica")
    lienzo.setAuthor("Mi Ruta")
    lienzo.setSubject(f"Resultado de orientación {datos['codigo']}")

    lienzo.setFillColor(FONDO)
    lienzo.rect(0, 0, ancho_pagina, alto_pagina, fill=1, stroke=0)
    lienzo.setFillColor(AZUL)
    lienzo.rect(0, alto_pagina - 154, ancho_pagina, 154, fill=1, stroke=0)
    lienzo.setFillColor(AZUL_CLARO)
    lienzo.rect(0, alto_pagina - 158, ancho_pagina, 4, fill=1, stroke=0)

    margen = 54
    lienzo.setFillColor(white)
    lienzo.setFont("Helvetica-Bold", 11)
    lienzo.drawString(margen, alto_pagina - 47, "MI RUTA")
    lienzo.setFont("Helvetica-Bold", 25)
    lienzo.drawString(margen, alto_pagina - 86, "Certificado de orientación académica")
    lienzo.setFont("Helvetica", 9)
    lienzo.drawString(margen, alto_pagina - 119, f"Folio: {datos['codigo']}")
    fecha = _fecha_legible(datos["fecha_creacion"])
    lienzo.drawRightString(
        ancho_pagina - margen, alto_pagina - 119, f"Fecha de emisión: {fecha}"
    )

    estudiante = datos["estudiante"]
    recomendacion = datos["recomendacion"]
    carrera = recomendacion["carrera"]
    es_empate = bool(datos.get("es_empate"))
    if es_empate and datos.get("carreras_empatadas"):
        texto_carrera = " · ".join(
            elemento["nombre"] for elemento in datos["carreras_empatadas"]
        )
        etiqueta_carrera = "Áreas académicas recomendadas · afinidad compartida"
        descripcion_carrera = (
            "Estas áreas obtuvieron el mismo puntaje superior; su orden no expresa "
            "preferencia entre ellas."
        )
        tamano_carrera = 14
        maximo_lineas_carrera = 3
    else:
        texto_carrera = carrera["nombre"]
        etiqueta_carrera = "Área académica recomendada"
        descripcion_carrera = carrera["descripcion_breve"]
        tamano_carrera = 19
        maximo_lineas_carrera = 2

    y = alto_pagina - 202
    lienzo.setFillColor(GRIS)
    lienzo.setFont("Helvetica", 10)
    lienzo.drawString(margen, y, "Se extiende a")
    y -= 31
    y = _dibujar_parrafo(
        lienzo,
        estudiante["nombre_completo"],
        margen,
        y,
        ancho_pagina - 2 * margen,
        "Helvetica-Bold",
        20,
        24,
        AZUL,
        maximo_lineas=2,
    )
    y -= 8
    lienzo.setStrokeColor(GRIS_CLARO)
    lienzo.line(margen, y, ancho_pagina - margen, y)
    y -= 30

    lienzo.setFillColor(GRIS)
    lienzo.setFont("Helvetica", 10)
    lienzo.drawString(margen, y, etiqueta_carrera)
    y -= 30
    y = _dibujar_parrafo(
        lienzo,
        texto_carrera,
        margen,
        y,
        355,
        "Helvetica-Bold",
        tamano_carrera,
        23,
        VERDE,
        maximo_lineas=maximo_lineas_carrera,
    )
    lienzo.setFillColor(AZUL)
    lienzo.roundRect(ancho_pagina - margen - 106, y + 5, 106, 48, 8, fill=1, stroke=0)
    lienzo.setFillColor(white)
    lienzo.setFont("Helvetica-Bold", 17)
    lienzo.drawCentredString(
        ancho_pagina - margen - 53, y + 31, f"{recomendacion['afinidad']:.1f} %"
    )
    lienzo.setFont("Helvetica", 8)
    lienzo.drawCentredString(ancho_pagina - margen - 53, y + 17, "AFINIDAD")
    y -= 18
    y = _dibujar_parrafo(
        lienzo,
        descripcion_carrera,
        margen,
        y,
        ancho_pagina - 2 * margen,
        "Helvetica",
        10,
        14,
        GRIS,
        maximo_lineas=2,
    )
    y -= 22

    lienzo.setFillColor(AZUL)
    lienzo.setFont("Helvetica-Bold", 11)
    titulo_evidencias = (
        "Evidencias de la afinidad compartida"
        if es_empate
        else "Evidencias principales"
    )
    lienzo.drawString(margen, y, titulo_evidencias)
    y -= 22
    for evidencia in _seleccionar_evidencias(recomendacion, es_empate):
        lienzo.setFillColor(VERDE)
        lienzo.circle(margen + 4, y + 3, 2.5, fill=1, stroke=0)
        y = _dibujar_parrafo(
            lienzo,
            evidencia["razon"],
            margen + 16,
            y,
            ancho_pagina - 2 * margen - 16,
            "Helvetica",
            9,
            12,
            GRIS,
            maximo_lineas=2,
        )
        y -= 8

    cuadro_y = 72
    lienzo.setFillColor(white)
    lienzo.setStrokeColor(GRIS_CLARO)
    lienzo.roundRect(
        margen,
        cuadro_y,
        ancho_pagina - 2 * margen,
        70,
        7,
        fill=1,
        stroke=1,
    )
    lienzo.setFillColor(AZUL)
    lienzo.setFont("Helvetica-Bold", 8)
    lienzo.drawString(margen + 13, cuadro_y + 50, "ALCANCE DEL DOCUMENTO")
    _dibujar_parrafo(
        lienzo,
        datos["aviso"],
        margen + 13,
        cuadro_y + 35,
        ancho_pagina - 2 * margen - 26,
        "Helvetica",
        7.5,
        10,
        GRIS,
        maximo_lineas=3,
    )
    lienzo.setFillColor(GRIS)
    lienzo.setFont("Helvetica", 7)
    lienzo.drawCentredString(
        ancho_pagina / 2,
        42,
        "Documento generado por Mi Ruta · No acredita ni certifica competencias.",
    )

    lienzo.showPage()
    lienzo.save()
    return memoria.getvalue()
