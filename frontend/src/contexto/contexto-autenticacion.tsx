import {
  createContext,
  type ReactNode,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
} from "react"

import { api } from "@/lib/api"
import {
  guardarTokenAcceso,
  obtenerTokenAcceso,
  retirarTokenAcceso,
} from "@/lib/credencial"
import type { CargaInicioSesion, CargaRegistro, Usuario } from "@/tipos/api"

interface ValorAutenticacion {
  usuario: Usuario | null
  cargandoSesion: boolean
  estaAutenticado: boolean
  esAdministrador: boolean
  iniciarSesion: (carga: CargaInicioSesion) => Promise<Usuario>
  registrar: (carga: CargaRegistro) => Promise<Usuario>
  cerrarSesion: () => void
}

const ContextoAutenticacion = createContext<ValorAutenticacion | null>(null)

export function ProveedorAutenticacion({ children }: { children: ReactNode }) {
  const [usuario, definirUsuario] = useState<Usuario | null>(null)
  const [cargandoSesion, definirCargandoSesion] = useState(Boolean(obtenerTokenAcceso()))

  const cerrarSesion = useCallback(() => {
    retirarTokenAcceso()
    definirUsuario(null)
    definirCargandoSesion(false)
  }, [])

  useEffect(() => {
    const tokenAcceso = obtenerTokenAcceso()
    if (!tokenAcceso) {
      definirCargandoSesion(false)
      return
    }
    const controlador = new AbortController()
    api
      .obtenerPerfil(controlador.signal)
      .then(definirUsuario)
      .catch((error: unknown) => {
        if (error instanceof DOMException && error.name === "AbortError") return
        cerrarSesion()
      })
      .finally(() => {
        if (!controlador.signal.aborted) definirCargandoSesion(false)
      })
    return () => controlador.abort()
  }, [cerrarSesion])

  useEffect(() => {
    window.addEventListener("mi-ruta:sesion-cerrada", cerrarSesion)
    return () => window.removeEventListener("mi-ruta:sesion-cerrada", cerrarSesion)
  }, [cerrarSesion])

  const autenticar = useCallback(
    async (accion: () => ReturnType<typeof api.iniciarSesion>) => {
      const sesion = await accion()
      guardarTokenAcceso(sesion.token_acceso)
      definirUsuario(sesion.usuario)
      return sesion.usuario
    },
    [],
  )

  const valor = useMemo<ValorAutenticacion>(
    () => ({
      usuario,
      cargandoSesion,
      estaAutenticado: Boolean(usuario),
      esAdministrador: usuario?.rol === "administrador",
      iniciarSesion: (carga) => autenticar(() => api.iniciarSesion(carga)),
      registrar: (carga) => autenticar(() => api.registrar(carga)),
      cerrarSesion,
    }),
    [autenticar, cargandoSesion, cerrarSesion, usuario],
  )

  return (
    <ContextoAutenticacion.Provider value={valor}>
      {children}
    </ContextoAutenticacion.Provider>
  )
}

export function usarAutenticacion() {
  const contexto = useContext(ContextoAutenticacion)
  if (!contexto) {
    throw new Error("usarAutenticacion debe usarse dentro de ProveedorAutenticacion")
  }
  return contexto
}
