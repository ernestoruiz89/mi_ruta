import { type FormEvent, useState } from "react"
import { UserPlus as AgregarUsuario } from "lucide-react"
import { Link, Navigate, useNavigate } from "react-router-dom"

import { Alerta, DescripcionAlerta } from "@/componentes/ui/alerta"
import { Boton } from "@/componentes/ui/boton"
import { Entrada } from "@/componentes/ui/entrada"
import { Etiqueta } from "@/componentes/ui/etiqueta"
import { ContenidoTarjeta, DescripcionTarjeta, EncabezadoTarjeta, Tarjeta, TituloTarjeta } from "@/componentes/ui/tarjeta"
import { usarAutenticacion } from "@/contexto/contexto-autenticacion"
import { obtenerMensajeError } from "@/lib/api"

export function PaginaRegistro() {
  const navegar = useNavigate()
  const { registrar, estaAutenticado } = usarAutenticacion()
  const [nombreCompleto, definirNombreCompleto] = useState("")
  const [correo, definirCorreo] = useState("")
  const [contrasena, definirContrasena] = useState("")
  const [mensajeError, definirMensajeError] = useState<string | null>(null)
  const [enviando, definirEnviando] = useState(false)

  if (estaAutenticado) return <Navigate to="/test" replace />

  const enviar = async (evento: FormEvent<HTMLFormElement>) => {
    evento.preventDefault()
    definirEnviando(true)
    definirMensajeError(null)
    try {
      await registrar({ nombre_completo: nombreCompleto, correo, contrasena })
      navegar("/test", { replace: true })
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
          <span className="mb-2 flex size-11 items-center justify-center rounded-xl bg-secondary text-primary"><AgregarUsuario aria-hidden="true" /></span>
          <TituloTarjeta className="text-2xl">Crear cuenta</TituloTarjeta>
          <DescripcionTarjeta>Tu cuenta mantiene privado el historial de evaluaciones.</DescripcionTarjeta>
        </EncabezadoTarjeta>
        <ContenidoTarjeta>
          <form className="space-y-5" onSubmit={enviar}>
            <div className="space-y-2"><Etiqueta htmlFor="nombre_completo">Nombre completo</Etiqueta><Entrada id="nombre_completo" autoComplete="name" required minLength={2} maxLength={120} value={nombreCompleto} onChange={(evento) => definirNombreCompleto(evento.target.value)} /></div>
            <div className="space-y-2"><Etiqueta htmlFor="correo">Correo electrónico</Etiqueta><Entrada id="correo" type="email" autoComplete="email" required value={correo} onChange={(evento) => definirCorreo(evento.target.value)} /></div>
            <div className="space-y-2"><Etiqueta htmlFor="contrasena">Contraseña</Etiqueta><Entrada id="contrasena" type="password" autoComplete="new-password" minLength={8} maxLength={128} required value={contrasena} onChange={(evento) => definirContrasena(evento.target.value)} /><p className="text-xs text-muted-foreground">Mínimo 8 caracteres, con al menos una letra y un número.</p></div>
            {mensajeError && <Alerta variante="destructiva"><DescripcionAlerta>{mensajeError}</DescripcionAlerta></Alerta>}
            <Boton type="submit" className="w-full" disabled={enviando}><AgregarUsuario aria-hidden="true" />{enviando ? "Creando cuenta…" : "Registrarme"}</Boton>
            <p className="text-center text-sm text-muted-foreground">¿Ya tienes cuenta? <Link className="font-semibold text-primary hover:underline" to="/iniciar-sesion">Inicia sesión</Link></p>
          </form>
        </ContenidoTarjeta>
      </Tarjeta>
    </div>
  )
}
