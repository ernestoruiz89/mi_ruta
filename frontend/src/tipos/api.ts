export type IdentificadorApi = number | string

export type CategoriaPregunta = "intereses" | "habilidades" | "materias" | string

export type RolUsuario = "usuario" | "administrador"

export interface Usuario {
  id: number
  nombre_completo: string
  correo: string
  rol: RolUsuario
  activo: boolean
  fecha_creacion: string
  ultimo_acceso: string | null
  total_evaluaciones?: number
}

export interface SesionAutenticacion {
  usuario: Usuario
  token_acceso: string
}

export interface CargaInicioSesion {
  correo: string
  contrasena: string
}

export interface CargaRegistro extends CargaInicioSesion {
  nombre_completo: string
}

export interface CargaUsuarioAdministracion extends CargaRegistro {
  rol: RolUsuario
}

export interface OpcionCuestionario {
  id: IdentificadorApi
  texto: string
  orden: number
}

export interface PreguntaCuestionario {
  id: IdentificadorApi
  texto: string
  categoria: CategoriaPregunta
  orden: number
  opciones: OpcionCuestionario[]
}

export interface CategoriaCuestionario {
  clave: string
  nombre: string
  descripcion?: string
}

export interface Cuestionario {
  version: string
  categorias: CategoriaCuestionario[]
  total: number
  preguntas: PreguntaCuestionario[]
}

export interface DatosFormularioEstudiante {
  nombre_completo: string
  correo: string
  edad: string
  nivel_educativo: string
}

export interface Estudiante {
  nombre_completo: string
  correo?: string | null
  edad?: number | null
  nivel_educativo?: string | null
}

export interface Carrera {
  id?: number
  slug: string
  nombre: string
  descripcion_breve: string
  color: string
  habilidades: string[]
  proximos_pasos: string[]
}

export interface CarreraAdministracion extends Carrera {
  id: number
  orden: number
  activa: boolean
}

export interface OpcionAdministracion {
  id?: number
  texto: string
  orden?: number
  activa?: boolean
  carrera_id: number
  puntos: number
  razon: string
}

export interface PreguntaAdministracion {
  id: number
  clave: string
  texto: string
  categoria: string
  orden: number
  version: string
  activa: boolean
  opciones: OpcionAdministracion[]
}

export interface CargaCarreraAdministracion {
  nombre: string
  descripcion_breve: string
  color: string
  habilidades: string[]
  proximos_pasos: string[]
}

export interface CargaPreguntaAdministracion {
  texto: string
  categoria: string
  activa?: boolean
  opciones: OpcionAdministracion[]
}

export interface ConfiguracionCuestionario {
  preguntas_aleatorias: boolean
  opciones_aleatorias: boolean
}

export interface Evidencia {
  categoria: string
  pregunta: string
  opcion: string
  razon: string
  puntos: number
  carrera?: Pick<Carrera, "slug" | "nombre">
}

export interface Recomendacion {
  carrera: Carrera
  puntos: number
  puntos_maximos: number
  afinidad: number
  explicacion: string
  evidencias: Evidencia[]
}

export interface ElementoClasificacion {
  carrera: Carrera
  puntos: number
  puntos_maximos: number
  afinidad: number
  posicion: number
  es_superior: boolean
}

export interface ResultadoEvaluacion {
  codigo: string
  fecha_creacion: string
  estudiante: Estudiante
  recomendacion: Recomendacion
  clasificacion: ElementoClasificacion[]
  es_empate: boolean
  carreras_empatadas: Carrera[]
  aviso: string
}

export interface CargaCrearEvaluacion {
  version_cuestionario: string
  estudiante: Estudiante
  respuestas: Array<{
    pregunta_id: IdentificadorApi
    opcion_id: IdentificadorApi
  }>
}

export interface ResumenEvaluacion {
  codigo: string
  fecha_creacion: string
  estudiante: Estudiante
  recomendacion: {
    carrera: Carrera
    afinidad: number
    puntos: number
  }
  es_empate: boolean
}

export interface Paginacion {
  pagina: number
  por_pagina: number
  total: number
  paginas: number
  tiene_siguiente: boolean
  tiene_anterior: boolean
}

export interface DatosHistorial {
  elementos: ResumenEvaluacion[]
  paginacion: Paginacion
}

export interface ResumenEvaluacionPublica {
  fecha_creacion: string
  recomendacion: {
    carrera: Carrera
    afinidad: number
  }
  es_empate: boolean
}

export interface DatosHistorialPublico {
  elementos: ResumenEvaluacionPublica[]
  paginacion: Paginacion
}

export interface EstadisticaCarrera {
  carrera: Carrera
  cantidad: number
  porcentaje: number
}

export interface Estadisticas {
  total_evaluaciones: number
  afinidad_promedio: number
  ultima_fecha: string | null
  por_carrera: EstadisticaCarrera[]
}
