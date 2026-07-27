import {
  createContext,
  type ReactNode,
  useContext,
  useEffect,
  useMemo,
  useState,
} from "react"

import type {
  DatosFormularioEstudiante,
  IdentificadorApi,
  ResultadoEvaluacion,
} from "@/tipos/api"

const CLAVE_ALMACENAMIENTO = "mi-ruta:evaluacion"

const estudianteVacio: DatosFormularioEstudiante = {
  nombre_completo: "",
  correo: "",
  edad: "",
  nivel_educativo: "",
}

interface EstadoEvaluacionGuardado {
  estudiante: DatosFormularioEstudiante
  respuestas: Record<string, IdentificadorApi>
  pasoActual: number
  versionCuestionario: string | null
}

interface ValorContextoEvaluacion extends EstadoEvaluacionGuardado {
  ultimoResultado: ResultadoEvaluacion | null
  definirEstudiante: (estudiante: DatosFormularioEstudiante) => void
  definirRespuesta: (idPregunta: IdentificadorApi, idOpcion: IdentificadorApi) => void
  definirPasoActual: (paso: number) => void
  sincronizarVersionCuestionario: (version: string) => void
  definirUltimoResultado: (resultado: ResultadoEvaluacion | null) => void
  reiniciarEvaluacion: () => void
}

const ContextoEvaluacion = createContext<ValorContextoEvaluacion | null>(null)

function cargarEstadoGuardado(): EstadoEvaluacionGuardado {
  if (typeof window === "undefined") {
    return {
      estudiante: estudianteVacio,
      respuestas: {},
      pasoActual: 0,
      versionCuestionario: null,
    }
  }

  try {
    const valorCrudo = window.sessionStorage.getItem(CLAVE_ALMACENAMIENTO)
    if (!valorCrudo) {
      return {
        estudiante: estudianteVacio,
        respuestas: {},
        pasoActual: 0,
        versionCuestionario: null,
      }
    }

    const valor = JSON.parse(valorCrudo) as Partial<EstadoEvaluacionGuardado>
    return {
      estudiante: { ...estudianteVacio, ...valor.estudiante },
      respuestas: valor.respuestas ?? {},
      pasoActual:
        typeof valor.pasoActual === "number" && valor.pasoActual >= 0 ? valor.pasoActual : 0,
      versionCuestionario:
        typeof valor.versionCuestionario === "string" ? valor.versionCuestionario : null,
    }
  } catch {
    return {
      estudiante: estudianteVacio,
      respuestas: {},
      pasoActual: 0,
      versionCuestionario: null,
    }
  }
}

export function ProveedorEvaluacion({ children }: { children: ReactNode }) {
  const [estadoGuardado, definirEstadoGuardado] = useState<EstadoEvaluacionGuardado>(
    cargarEstadoGuardado,
  )
  const [ultimoResultado, definirUltimoResultado] = useState<ResultadoEvaluacion | null>(null)

  useEffect(() => {
    window.sessionStorage.setItem(CLAVE_ALMACENAMIENTO, JSON.stringify(estadoGuardado))
  }, [estadoGuardado])

  const valor = useMemo<ValorContextoEvaluacion>(
    () => ({
      ...estadoGuardado,
      ultimoResultado,
      definirEstudiante: (estudiante) =>
        definirEstadoGuardado((actual) => ({ ...actual, estudiante })),
      definirRespuesta: (idPregunta, idOpcion) =>
        definirEstadoGuardado((actual) => ({
          ...actual,
          respuestas: { ...actual.respuestas, [String(idPregunta)]: idOpcion },
        })),
      definirPasoActual: (pasoActual) =>
        definirEstadoGuardado((actual) => ({ ...actual, pasoActual })),
      sincronizarVersionCuestionario: (versionCuestionario) =>
        definirEstadoGuardado((actual) => {
          if (actual.versionCuestionario === versionCuestionario) return actual
          return {
            ...actual,
            respuestas: {},
            pasoActual: 0,
            versionCuestionario,
          }
        }),
      definirUltimoResultado,
      reiniciarEvaluacion: () => {
        definirEstadoGuardado({
          estudiante: estudianteVacio,
          respuestas: {},
          pasoActual: 0,
          versionCuestionario: null,
        })
        definirUltimoResultado(null)
        window.sessionStorage.removeItem(CLAVE_ALMACENAMIENTO)
      },
    }),
    [estadoGuardado, ultimoResultado],
  )

  return <ContextoEvaluacion.Provider value={valor}>{children}</ContextoEvaluacion.Provider>
}

export function usarEvaluacion() {
  const contexto = useContext(ContextoEvaluacion)
  if (!contexto) {
    throw new Error("usarEvaluacion debe usarse dentro de ProveedorEvaluacion")
  }
  return contexto
}
