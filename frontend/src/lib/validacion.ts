import type {
  CargaCrearEvaluacion,
  DatosFormularioEstudiante,
  Estudiante,
  IdentificadorApi,
  PreguntaCuestionario,
} from "@/tipos/api"

export type ErroresEstudiante = Partial<Record<keyof DatosFormularioEstudiante, string>>

const PATRON_CORREO = /^[^\s@]+@[^\s@]+\.[^\s@]+$/

export function validarEstudiante(estudiante: DatosFormularioEstudiante): ErroresEstudiante {
  const errores: ErroresEstudiante = {}
  const nombreCompleto = estudiante.nombre_completo.trim()

  if (!nombreCompleto) {
    errores.nombre_completo = "Ingresa tu nombre para continuar."
  } else if (nombreCompleto.length < 2 || nombreCompleto.length > 120) {
    errores.nombre_completo = "El nombre debe tener entre 2 y 120 caracteres."
  }

  if (estudiante.correo.trim() && !PATRON_CORREO.test(estudiante.correo.trim())) {
    errores.correo = "Ingresa un correo válido o deja el campo vacío."
  }

  if (estudiante.edad.trim()) {
    const edad = Number(estudiante.edad)
    if (!Number.isInteger(edad) || edad < 10 || edad > 100) {
      errores.edad = "Ingresa una edad válida entre 10 y 100 años."
    }
  }

  if (estudiante.nivel_educativo.length > 80) {
    errores.nivel_educativo = "El nivel educativo es demasiado largo."
  }

  return errores
}

export function convertirEstudianteParaApi(estudiante: DatosFormularioEstudiante): Estudiante {
  return {
    nombre_completo: estudiante.nombre_completo.trim(),
    ...(estudiante.correo.trim() ? { correo: estudiante.correo.trim() } : {}),
    ...(estudiante.edad.trim() ? { edad: Number(estudiante.edad) } : {}),
    ...(estudiante.nivel_educativo.trim()
      ? { nivel_educativo: estudiante.nivel_educativo.trim() }
      : {}),
  }
}

export function crearCargaEvaluacion(
  estudiante: DatosFormularioEstudiante,
  preguntas: PreguntaCuestionario[],
  respuestas: Record<string, IdentificadorApi>,
  versionCuestionario: string,
): CargaCrearEvaluacion {
  const preguntaSinRespuesta = preguntas.find(
    (pregunta) => respuestas[String(pregunta.id)] === undefined,
  )

  if (preguntaSinRespuesta) {
    throw new Error("Faltan respuestas por completar.")
  }

  return {
    version_cuestionario: versionCuestionario,
    estudiante: convertirEstudianteParaApi(estudiante),
    respuestas: preguntas.map((pregunta) => ({
      pregunta_id: pregunta.id,
      opcion_id: respuestas[String(pregunta.id)],
    })),
  }
}
