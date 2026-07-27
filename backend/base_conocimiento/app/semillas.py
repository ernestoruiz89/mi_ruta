from __future__ import annotations

from typing import Any

from flask import current_app
from sqlalchemy import select

from .extensiones import bd
from .modelos import Carrera, ConfiguracionCuestionario, Opcion, Pregunta, Regla


ESPECIFICACIONES_CARRERAS: tuple[dict[str, Any], ...] = (
    {
        "slug": "inteligencia-artificial",
        "nombre": "Inteligencia Artificial",
        "descripcion": "Diseño de soluciones que identifican patrones, aprenden de datos y apoyan decisiones.",
        "color": "#2563EB",
        "orden": 1,
        "habilidades": ["Python", "Matemáticas", "Análisis de datos", "Pensamiento lógico"],
        "proximos_pasos": [
            "Practicar fundamentos de Python y estructuras de datos.",
            "Reforzar álgebra, estadística y probabilidad.",
            "Crear un proyecto pequeño de análisis o predicción con datos abiertos.",
        ],
    },
    {
        "slug": "diseno-ui-ux",
        "nombre": "Diseño de aplicaciones (UI/UX)",
        "descripcion": "Creación de experiencias digitales claras, accesibles y centradas en las personas.",
        "color": "#7C3AED",
        "orden": 2,
        "habilidades": ["Figma", "Prototipado", "Investigación de usuarios", "Diseño visual"],
        "proximos_pasos": [
            "Aprender jerarquía visual, accesibilidad y diseño responsivo.",
            "Prototipar en Figma una experiencia móvil sencilla.",
            "Probar el prototipo con usuarios y documentar las mejoras.",
        ],
    },
    {
        "slug": "ciberseguridad",
        "nombre": "Ciberseguridad",
        "descripcion": "Protección de sistemas, redes e información mediante análisis, prevención y respuesta.",
        "color": "#059669",
        "orden": 3,
        "habilidades": ["Redes", "Linux", "Análisis de riesgos", "Atención al detalle"],
        "proximos_pasos": [
            "Estudiar fundamentos de redes, sistemas operativos y Linux.",
            "Practicar de forma ética en laboratorios de seguridad controlados.",
            "Documentar amenazas, medidas preventivas y hallazgos técnicos.",
        ],
    },
    {
        "slug": "desarrollo-videojuegos",
        "nombre": "Desarrollo de videojuegos",
        "descripcion": "Construcción de experiencias interactivas combinando programación, arte, narrativa y diseño.",
        "color": "#EA580C",
        "orden": 4,
        "habilidades": ["Unity", "Programación", "Diseño de niveles", "Creatividad"],
        "proximos_pasos": [
            "Aprender fundamentos de un motor como Unity o Godot.",
            "Construir un prototipo breve con una mecánica principal.",
            "Iterar el juego a partir de pruebas con otras personas.",
        ],
    },
)


# Cada opción activa una única regla de tres puntos. Como se contestan nueve
# preguntas, la suma total siempre es 27 y el máximo por carrera también es 27.
ESPECIFICACIONES_PREGUNTAS: tuple[dict[str, Any], ...] = (
    {
        "clave": "interes_actividad",
        "texto": "¿Qué actividad te entusiasmaría más desarrollar en un proyecto personal?",
        "categoria": "intereses",
        "opciones": (
            ("analizar_datos", "Analizar datos para descubrir patrones y hacer predicciones.", "inteligencia-artificial", "Te interesa descubrir patrones y construir soluciones a partir de datos."),
            ("disenar_interfaz", "Diseñar una aplicación fácil de entender y agradable de usar.", "diseno-ui-ux", "Te motiva convertir necesidades humanas en experiencias digitales claras."),
            ("proteger_sistema", "Investigar cómo proteger un sistema frente a amenazas.", "ciberseguridad", "Te interesa anticipar riesgos y proteger información y sistemas."),
            ("crear_juego", "Crear un mundo interactivo con retos, historia y personajes.", "desarrollo-videojuegos", "Te entusiasma combinar creatividad y tecnología en experiencias interactivas."),
        ),
    },
    {
        "clave": "interes_problema",
        "texto": "¿Qué tipo de problema preferirías resolver?",
        "categoria": "intereses",
        "opciones": (
            ("predecir_resultado", "Predecir un resultado a partir de muchos ejemplos.", "inteligencia-artificial", "Disfrutas formular modelos y buscar relaciones en grandes conjuntos de información."),
            ("mejorar_usabilidad", "Mejorar una pantalla que confunde a sus usuarios.", "diseno-ui-ux", "Te atrae observar a las personas y simplificar su interacción con la tecnología."),
            ("hallar_vulnerabilidad", "Encontrar y corregir una vulnerabilidad antes de que sea explotada.", "ciberseguridad", "Te motiva investigar fallos y reducir riesgos de manera preventiva."),
            ("equilibrar_mecanicas", "Ajustar las reglas de un juego para que sea retador y divertido.", "desarrollo-videojuegos", "Te interesa diseñar sistemas interactivos y equilibrar la experiencia de juego."),
        ),
    },
    {
        "clave": "interes_proyecto_libre",
        "texto": "Si tuvieras una semana libre para aprender, ¿qué construirías?",
        "categoria": "intereses",
        "opciones": (
            ("asistente_inteligente", "Un asistente que clasifique información o sugiera respuestas.", "inteligencia-artificial", "Quieres experimentar con automatización, datos y comportamiento inteligente."),
            ("prototipo_aplicacion", "El prototipo navegable de una aplicación útil.", "diseno-ui-ux", "Prefieres materializar ideas mediante flujos, pantallas y prototipos."),
            ("laboratorio_seguridad", "Un laboratorio controlado para analizar la seguridad de una red.", "ciberseguridad", "Te interesa aprender seguridad mediante observación y práctica responsable."),
            ("demostracion_jugable", "Una demostración jugable con una mecánica original.", "desarrollo-videojuegos", "Te atrae convertir una idea creativa en una experiencia que otras personas puedan jugar."),
        ),
    },
    {
        "clave": "habilidad_fortaleza",
        "texto": "¿Con cuál fortaleza te identificas más?",
        "categoria": "habilidades",
        "opciones": (
            ("patrones_logicos", "Reconozco patrones y sigo razonamientos lógicos.", "inteligencia-artificial", "Reconoces como fortaleza el razonamiento lógico y el análisis de patrones."),
            ("empatia_visual", "Comprendo necesidades y comunico ideas de forma visual.", "diseno-ui-ux", "Combinas empatía, comunicación y pensamiento visual."),
            ("investigacion_cuidadosa", "Investigo con paciencia y presto atención a pequeños detalles.", "ciberseguridad", "La investigación cuidadosa y la atención al detalle apoyan el análisis de seguridad."),
            ("sistemas_creativos", "Imagino reglas, historias y formas creativas de interacción.", "desarrollo-videojuegos", "Tu creatividad se orienta a construir sistemas, historias e interacción."),
        ),
    },
    {
        "clave": "habilidad_herramientas",
        "texto": "¿Qué conjunto de herramientas o conocimientos te gustaría dominar?",
        "categoria": "habilidades",
        "opciones": (
            ("python_matematicas", "Python, matemáticas y análisis de datos.", "inteligencia-artificial", "Quieres desarrollar la base técnica para modelar y analizar datos."),
            ("figma_investigacion", "Figma, prototipado e investigación de usuarios.", "diseno-ui-ux", "Te interesa dominar herramientas para diseñar y validar experiencias."),
            ("redes_linux", "Redes, Linux y análisis de riesgos.", "ciberseguridad", "Quieres comprender la infraestructura y evaluar sus riesgos."),
            ("motor_arte", "Motores de juego, programación, arte y sonido.", "desarrollo-videojuegos", "Buscas integrar disciplinas técnicas y creativas en un producto interactivo."),
        ),
    },
    {
        "clave": "habilidad_forma_trabajo",
        "texto": "¿Qué forma de trabajo disfrutas más?",
        "categoria": "habilidades",
        "opciones": (
            ("experimentar_medir", "Plantear hipótesis, experimentar y medir resultados.", "inteligencia-artificial", "Disfrutas aprender mediante experimentos y resultados medibles."),
            ("observar_iterar", "Observar a usuarios, prototipar e iterar con comentarios.", "diseno-ui-ux", "Valoras la retroalimentación y la mejora iterativa centrada en usuarios."),
            ("auditar_documentar", "Revisar sistemáticamente, detectar fallos y documentar hallazgos.", "ciberseguridad", "Tu forma de trabajo favorece auditorías metódicas y trazables."),
            ("construir_probar", "Construir una versión, probarla y ajustar la experiencia.", "desarrollo-videojuegos", "Te motiva crear, probar y ajustar ciclos de interacción."),
        ),
    },
    {
        "clave": "materia_favorita",
        "texto": "¿Qué grupo de materias disfrutas más?",
        "categoria": "materias",
        "opciones": (
            ("matematicas_estadistica", "Matemáticas, estadística y programación.", "inteligencia-artificial", "Tu afinidad por matemáticas, estadística y programación se relaciona con el trabajo basado en datos."),
            ("arte_comunicacion", "Arte, comunicación y diseño.", "diseno-ui-ux", "Disfrutas materias que fortalecen la comunicación visual y el diseño."),
            ("redes_sistemas", "Redes, sistemas operativos e informática.", "ciberseguridad", "Te atraen materias que explican cómo funcionan y se conectan los sistemas."),
            ("fisica_programacion", "Física, programación y expresión artística.", "desarrollo-videojuegos", "Te interesa una mezcla de programación, simulación y expresión creativa."),
        ),
    },
    {
        "clave": "materia_tema",
        "texto": "¿Cuál tema elegirías para una exposición?",
        "categoria": "materias",
        "opciones": (
            ("algoritmos_datos", "Algoritmos que aprenden de ejemplos y datos.", "inteligencia-artificial", "Te interesa comprender algoritmos que extraen conocimiento de datos."),
            ("interaccion_humana", "Cómo interactúan las personas con computadoras y aplicaciones.", "diseno-ui-ux", "Te interesa estudiar la relación entre las personas y los productos digitales."),
            ("criptografia_privacidad", "Criptografía, privacidad y protección de información.", "ciberseguridad", "Te atraen los principios que resguardan la información y la privacidad."),
            ("graficos_simulacion", "Gráficos, simulación y creación de mundos virtuales.", "desarrollo-videojuegos", "Te interesan los fundamentos técnicos de los entornos interactivos."),
        ),
    },
    {
        "clave": "materia_proyecto_clase",
        "texto": "¿Qué proyecto final de clase escogerías?",
        "categoria": "materias",
        "opciones": (
            ("modelo_prediccion", "Un modelo que estime resultados con datos reales.", "inteligencia-artificial", "Elegirías aplicar datos y modelos a un problema concreto."),
            ("rediseno_accesible", "El rediseño accesible de una aplicación existente.", "diseno-ui-ux", "Elegirías mejorar la claridad y accesibilidad de una experiencia."),
            ("plan_seguridad", "Un plan de seguridad con riesgos y medidas preventivas.", "ciberseguridad", "Elegirías analizar amenazas y proponer controles de protección."),
            ("nivel_interactivo", "Un nivel jugable que integre reglas, arte y sonido.", "desarrollo-videojuegos", "Elegirías integrar programación, diseño y creatividad en una experiencia jugable."),
        ),
    },
)


def sembrar_base_datos() -> None:
    """Crea los datos iniciales sin sobrescribir cambios administrativos."""
    try:
        if bd.session.get(ConfiguracionCuestionario, 1) is None:
            bd.session.add(
                ConfiguracionCuestionario(
                    id=1,
                    preguntas_aleatorias=False,
                    opciones_aleatorias=False,
                )
            )
        carreras: dict[str, Carrera] = {}
        for datos_carrera in ESPECIFICACIONES_CARRERAS:
            carrera = bd.session.scalar(
                select(Carrera).where(Carrera.slug == datos_carrera["slug"])
            )
            if carrera is None:
                carrera = Carrera(**datos_carrera, activa=True)
                bd.session.add(carrera)
            carreras[carrera.slug] = carrera

        bd.session.flush()
        version = current_app.config.get("VERSION_CUESTIONARIO", "1.0")

        for orden_pregunta, datos_pregunta in enumerate(
            ESPECIFICACIONES_PREGUNTAS, start=1
        ):
            pregunta = bd.session.scalar(
                select(Pregunta).where(Pregunta.clave == datos_pregunta["clave"])
            )
            if pregunta is not None:
                continue
            pregunta = Pregunta(
                clave=datos_pregunta["clave"],
                texto=datos_pregunta["texto"],
                categoria=datos_pregunta["categoria"],
                orden=orden_pregunta,
                version=version,
                activa=True,
            )
            bd.session.add(pregunta)
            bd.session.flush()

            opciones_base = datos_pregunta["opciones"]
            desplazamiento = (orden_pregunta - 1) % len(opciones_base)
            opciones_rotadas = (
                opciones_base[desplazamiento:] + opciones_base[:desplazamiento]
            )
            for orden_opcion, datos_opcion in enumerate(opciones_rotadas, start=1):
                clave, texto, slug_carrera, razon = datos_opcion
                opcion = Opcion(
                    pregunta=pregunta,
                    clave=clave,
                    texto=texto,
                    orden=orden_opcion,
                    activa=True,
                )
                bd.session.add(opcion)
                bd.session.flush()

                carrera_destino = carreras[slug_carrera]
                bd.session.add(
                    Regla(
                        opcion=opcion,
                        carrera=carrera_destino,
                        puntos=3,
                        razon=razon,
                    )
                )

        bd.session.commit()
    except Exception:
        bd.session.rollback()
        raise
