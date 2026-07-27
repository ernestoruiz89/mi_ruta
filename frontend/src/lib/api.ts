import type {
  CarreraAdministracion,
  CargaCarreraAdministracion,
  CargaCrearEvaluacion,
  CargaInicioSesion,
  CargaPreguntaAdministracion,
  CargaRegistro,
  CargaUsuarioAdministracion,
  ConfiguracionCuestionario,
  Cuestionario,
  DatosHistorial,
  DatosHistorialPublico,
  Estadisticas,
  PreguntaAdministracion,
  ResultadoEvaluacion,
  SesionAutenticacion,
  Usuario,
} from "@/tipos/api"
import { obtenerTokenAcceso, retirarTokenAcceso } from "@/lib/credencial"

const urlConfigurada = import.meta.env.VITE_URL_API?.trim()
export const URL_API = (urlConfigurada || "/api").replace(/\/$/, "")

type EnvoltorioApi<Tipo> = {
  datos: Tipo
}

type CuerpoError = {
  error?: {
    codigo?: string
    mensaje?: string
    detalles?: unknown
  }
}

export class ErrorApi extends Error {
  estado: number
  codigo?: string

  constructor(mensaje: string, estado: number, codigo?: string) {
    super(mensaje)
    this.name = "ErrorApi"
    this.estado = estado
    this.codigo = codigo
  }
}

async function solicitar<Tipo>(ruta: string, opciones?: RequestInit): Promise<Tipo> {
  let respuesta: Response

  try {
    respuesta = await fetch(`${URL_API}${ruta}`, {
      ...opciones,
      headers: {
        Accept: "application/json",
        ...(opciones?.body ? { "Content-Type": "application/json" } : {}),
        ...(obtenerTokenAcceso()
          ? { Authorization: `Bearer ${obtenerTokenAcceso()}` }
          : {}),
        ...opciones?.headers,
      },
    })
  } catch (error) {
    if (error instanceof DOMException && error.name === "AbortError") throw error
    throw new ErrorApi(
      "No pudimos conectar con el servicio. Verifica que el backend esté en ejecución.",
      0,
    )
  }

  if (!respuesta.ok) {
    let cuerpo: CuerpoError | null = null
    try {
      cuerpo = (await respuesta.json()) as CuerpoError
    } catch {
      // El servidor puede devolver HTML ante un error de infraestructura.
    }

    const mensaje =
      cuerpo?.error?.mensaje ||
      (respuesta.status === 404
        ? "No encontramos el recurso solicitado."
        : "Ocurrió un error al procesar la solicitud.")

    if (respuesta.status === 401 && !ruta.startsWith("/autenticacion/")) {
      retirarTokenAcceso()
      window.dispatchEvent(new Event("mi-ruta:sesion-cerrada"))
    }
    throw new ErrorApi(mensaje, respuesta.status, cuerpo?.error?.codigo)
  }

  const cuerpo = (await respuesta.json()) as EnvoltorioApi<Tipo>
  return cuerpo.datos
}

export const api = {
  registrar(carga: CargaRegistro) {
    return solicitar<SesionAutenticacion>("/autenticacion/registro", {
      method: "POST",
      body: JSON.stringify(carga),
    })
  },

  iniciarSesion(carga: CargaInicioSesion) {
    return solicitar<SesionAutenticacion>("/autenticacion/iniciar-sesion", {
      method: "POST",
      body: JSON.stringify(carga),
    })
  },

  obtenerPerfil(senal?: AbortSignal) {
    return solicitar<Usuario>("/autenticacion/perfil", { signal: senal })
  },

  obtenerCuestionario(senal?: AbortSignal) {
    return solicitar<Cuestionario>("/cuestionario", { signal: senal })
  },

  crearEvaluacion(carga: CargaCrearEvaluacion) {
    return solicitar<ResultadoEvaluacion>("/evaluaciones", {
      method: "POST",
      body: JSON.stringify(carga),
    })
  },

  obtenerEvaluacion(codigo: string, senal?: AbortSignal) {
    return solicitar<ResultadoEvaluacion>(`/evaluaciones/${encodeURIComponent(codigo)}`, {
      signal: senal,
    })
  },

  obtenerHistorial(pagina = 1, porPagina = 20, senal?: AbortSignal) {
    const parametros = new URLSearchParams({
      pagina: String(pagina),
      por_pagina: String(porPagina),
    })
    return solicitar<DatosHistorial>(`/evaluaciones?${parametros.toString()}`, { signal: senal })
  },

  obtenerHistorialPublico(pagina = 1, porPagina = 20, senal?: AbortSignal) {
    const parametros = new URLSearchParams({
      pagina: String(pagina),
      por_pagina: String(porPagina),
    })
    return solicitar<DatosHistorialPublico>(
      `/evaluaciones/resumen-publico?${parametros.toString()}`,
      { signal: senal },
    )
  },

  obtenerEstadisticas(senal?: AbortSignal) {
    return solicitar<Estadisticas>("/estadisticas", { signal: senal })
  },

  obtenerEstadisticasPublicas(senal?: AbortSignal) {
    return solicitar<Estadisticas>("/estadisticas/resumen-publico", { signal: senal })
  },

  async descargarCertificado(codigo: string) {
    const tokenAcceso = obtenerTokenAcceso()
    const respuesta = await fetch(
      `${URL_API}/evaluaciones/${encodeURIComponent(codigo)}/certificado`,
      {
        headers: tokenAcceso ? { Authorization: `Bearer ${tokenAcceso}` } : {},
      },
    )
    if (!respuesta.ok) {
      throw new ErrorApi("No pudimos descargar el certificado.", respuesta.status)
    }
    return respuesta.blob()
  },

  obtenerUsuarios() {
    return solicitar<Usuario[]>("/administracion/usuarios")
  },

  obtenerConfiguracionCuestionario() {
    return solicitar<ConfiguracionCuestionario>("/administracion/configuracion")
  },

  actualizarConfiguracionCuestionario(cambios: Partial<ConfiguracionCuestionario>) {
    return solicitar<ConfiguracionCuestionario>("/administracion/configuracion", {
      method: "PUT",
      body: JSON.stringify(cambios),
    })
  },

  crearUsuario(carga: CargaUsuarioAdministracion) {
    return solicitar<Usuario>("/administracion/usuarios", {
      method: "POST",
      body: JSON.stringify(carga),
    })
  },

  actualizarUsuario(
    id: number,
    cambios: Partial<Pick<Usuario, "activo" | "rol">> & { contrasena?: string },
  ) {
    return solicitar<Usuario>(`/administracion/usuarios/${id}`, {
      method: "PUT",
      body: JSON.stringify(cambios),
    })
  },

  obtenerCarrerasAdministracion() {
    return solicitar<CarreraAdministracion[]>("/administracion/carreras")
  },

  crearCarrera(carga: CargaCarreraAdministracion) {
    return solicitar<CarreraAdministracion>("/administracion/carreras", {
      method: "POST",
      body: JSON.stringify(carga),
    })
  },

  actualizarCarrera(id: number, cambios: Partial<CargaCarreraAdministracion> & { activa?: boolean }) {
    return solicitar<CarreraAdministracion>(`/administracion/carreras/${id}`, {
      method: "PUT",
      body: JSON.stringify(cambios),
    })
  },

  obtenerPreguntasAdministracion() {
    return solicitar<PreguntaAdministracion[]>("/administracion/preguntas")
  },

  crearPregunta(carga: CargaPreguntaAdministracion) {
    return solicitar<PreguntaAdministracion>("/administracion/preguntas", {
      method: "POST",
      body: JSON.stringify(carga),
    })
  },

  actualizarPregunta(id: number, cambios: Partial<CargaPreguntaAdministracion>) {
    return solicitar<PreguntaAdministracion>(`/administracion/preguntas/${id}`, {
      method: "PUT",
      body: JSON.stringify(cambios),
    })
  },

  desactivarPregunta(id: number) {
    return solicitar<PreguntaAdministracion>(`/administracion/preguntas/${id}`, {
      method: "DELETE",
    })
  },
}

export function obtenerMensajeError(error: unknown) {
  return error instanceof Error
    ? error.message
    : "Ocurrió un error inesperado. Intenta nuevamente."
}
