import type { ReactNode } from "react"
import { Navigate, useLocation } from "react-router-dom"

import { CargandoPagina } from "@/componentes/estado-pagina"
import { usarAutenticacion } from "@/contexto/contexto-autenticacion"

export function RutaProtegida({ children }: { children: ReactNode }) {
  const ubicacion = useLocation()
  const { estaAutenticado, cargandoSesion } = usarAutenticacion()
  if (cargandoSesion) return <CargandoPagina etiqueta="Verificando sesión…" />
  if (!estaAutenticado) {
    return <Navigate to="/iniciar-sesion" replace state={{ desde: ubicacion.pathname }} />
  }
  return children
}

export function RutaAdministrador({ children }: { children: ReactNode }) {
  const { esAdministrador, cargandoSesion } = usarAutenticacion()
  if (cargandoSesion) return <CargandoPagina etiqueta="Verificando permisos…" />
  if (!esAdministrador) return <Navigate to="/" replace />
  return children
}
