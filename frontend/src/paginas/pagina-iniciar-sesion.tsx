import { type FormEvent, useState } from "react"
import { LogIn as Ingresar, ShieldCheck as EscudoVerificado } from "lucide-react"
import { Link, Navigate, useLocation, useNavigate } from "react-router-dom"

import { Alerta, DescripcionAlerta } from "@/componentes/ui/alerta"
import { Boton } from "@/componentes/ui/boton"
import { Entrada } from "@/componentes/ui/entrada"
import { Etiqueta } from "@/componentes/ui/etiqueta"
import {
  ContenidoTarjeta,
  DescripcionTarjeta,
  EncabezadoTarjeta,
  Tarjeta,
  TituloTarjeta,
} from "@/componentes/ui/tarjeta"
import { usarAutenticacion } from "@/contexto/contexto-autenticacion"
import { obtenerMensajeError } from "@/lib/api"

export function PaginaIniciarSesion() {
  const navegar = useNavigate()
  const ubicacion = useLocation()
  const { iniciarSesion, estaAutenticado, esAdministrador } = usarAutenticacion()
  const [correo, definirCorreo] = useState("")
  const [contrasena, definirContrasena] = useState("")
  const [mensajeError, definirMensajeError] = useState<string | null>(null)
  const [enviando, definirEnviando] = useState(false)

  if (estaAutenticado) {
    return <Navigate to={esAdministrador ? "/administracion" : "/test"} replace />
  }

  const enviar = async (evento: FormEvent<HTMLFormElement>) => {
    evento.preventDefault()
    definirEnviando(true)
    definirMensajeError(null)
    try {
      const usuario = await iniciarSesion({ correo, contrasena })
      const desde = (ubicacion.state as { desde?: string } | null)?.desde
      navegar(usuario.rol === "administrador" ? "/administracion" : desde || "/test", {
        replace: true,
      })
    } catch (error) {
      definirMensajeError(obtenerMensajeError(error))
    } finally {
      definirEnviando(false)
    }
  }

  return (
    <div className="rejilla-contenido">
      <Tarjeta className="mx-auto max-w-md overflow-hidden">
        <div className="h-1.5 bg-primary" aria-hidden="true" />
        <EncabezadoTarjeta>
          <span className="mb-2 flex size-11 items-center justify-center rounded-xl bg-secondary text-primary">
            <EscudoVerificado aria-hidden="true" />
          </span>
          <TituloTarjeta className="text-2xl">Iniciar sesión</TituloTarjeta>
          <DescripcionTarjeta>
            Accede al test y a tu historial personal. Las cuentas administrativas abren el panel de gestión.
          </DescripcionTarjeta>
        </EncabezadoTarjeta>
        <ContenidoTarjeta>
          <form className="space-y-5" onSubmit={enviar}>
            <div className="space-y-2">
              <Etiqueta htmlFor="correo">Correo electrónico</Etiqueta>
              <Entrada id="correo" type="email" autoComplete="email" required value={correo} onChange={(evento) => definirCorreo(evento.target.value)} />
            </div>
            <div className="space-y-2">
              <Etiqueta htmlFor="contrasena">Contraseña</Etiqueta>
              <Entrada id="contrasena" type="password" autoComplete="current-password" required value={contrasena} onChange={(evento) => definirContrasena(evento.target.value)} />
            </div>
            {mensajeError && (
              <Alerta variante="destructiva"><DescripcionAlerta>{mensajeError}</DescripcionAlerta></Alerta>
            )}
            <Boton type="submit" className="w-full" disabled={enviando}>
              <Ingresar aria-hidden="true" />
              {enviando ? "Verificando…" : "Ingresar"}
            </Boton>
            <p className="text-center text-sm text-muted-foreground">
              ¿Aún no tienes cuenta? <Link className="font-semibold text-primary hover:underline" to="/registro">Regístrate</Link>
            </p>
          </form>
        </ContenidoTarjeta>
      </Tarjeta>
    </div>
  )
}
