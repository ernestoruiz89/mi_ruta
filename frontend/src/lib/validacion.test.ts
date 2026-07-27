import { describe as describir, expect as esperar, it as prueba } from "vitest"

import { crearCargaEvaluacion, validarEstudiante } from "@/lib/validacion"
import type { DatosFormularioEstudiante, PreguntaCuestionario } from "@/tipos/api"

const estudianteValido: DatosFormularioEstudiante = {
  nombre_completo: "Ana López",
  correo: "ana@example.com",
  edad: "17",
  nivel_educativo: "Secundaria en curso",
}

const preguntas: PreguntaCuestionario[] = [
  {
    id: 1,
    texto: "¿Qué actividad prefieres?",
    categoria: "intereses",
    orden: 1,
    opciones: [
      { id: 10, texto: "Resolver problemas", orden: 1 },
      { id: 11, texto: "Diseñar interfaces", orden: 2 },
    ],
  },
  {
    id: 2,
    texto: "¿Qué materia disfrutas?",
    categoria: "materias",
    orden: 2,
    opciones: [
      { id: 20, texto: "Matemáticas", orden: 1 },
      { id: 21, texto: "Arte", orden: 2 },
    ],
  },
]

describir("validación de una evaluación", () => {
  prueba("acepta un perfil válido y convierte los campos opcionales", () => {
    esperar(validarEstudiante(estudianteValido)).toEqual({})

    const carga = crearCargaEvaluacion(
      estudianteValido,
      preguntas,
      { "1": 10, "2": 20 },
      "1.0",
    )

    esperar(carga).toEqual({
      version_cuestionario: "1.0",
      estudiante: {
        nombre_completo: "Ana López",
        correo: "ana@example.com",
        edad: 17,
        nivel_educativo: "Secundaria en curso",
      },
      respuestas: [
        { pregunta_id: 1, opcion_id: 10 },
        { pregunta_id: 2, opcion_id: 20 },
      ],
    })
  })

  prueba("rechaza perfiles inválidos y respuestas incompletas", () => {
    esperar(
      validarEstudiante({
        nombre_completo: "A",
        correo: "correo-invalido",
        edad: "8",
        nivel_educativo: "",
      }),
    ).toEqual({
      nombre_completo: "El nombre debe tener entre 2 y 120 caracteres.",
      correo: "Ingresa un correo válido o deja el campo vacío.",
      edad: "Ingresa una edad válida entre 10 y 100 años.",
    })

    esperar(() =>
      crearCargaEvaluacion(estudianteValido, preguntas, { "1": 10 }, "1.0"),
    ).toThrow("Faltan respuestas por completar.")
  })

  prueba("omite campos opcionales vacíos y normaliza espacios exteriores", () => {
    const carga = crearCargaEvaluacion(
      {
        nombre_completo: "  Ana López  ",
        correo: "   ",
        edad: " ",
        nivel_educativo: "  ",
      },
      preguntas,
      { "1": 10, "2": 20 },
      "1.0",
    )

    esperar(carga.estudiante).toEqual({ nombre_completo: "Ana López" })
  })
})
