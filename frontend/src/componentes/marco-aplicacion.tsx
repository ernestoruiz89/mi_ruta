import type { ReactNode } from "react"
import {
  ClipboardList as ListaPortapapeles,
  Compass as Brujula,
  History as Historial,
  LogIn as Ingresar,
  LogOut as Salir,
  ShieldCheck as EscudoVerificado,
  UserPlus as AgregarUsuario,
} from "lucide-react"
import { Link, NavLink, useNavigate } from "react-router-dom"

import { Boton } from "@/componentes/ui/boton"
import { usarAutenticacion } from "@/contexto/contexto-autenticacion"
import { usarEvaluacion } from "@/contexto/contexto-evaluacion"
import { clases } from "@/lib/utilidades"

export function MarcoAplicacion({ children }: { children: ReactNode }) {
  const navegar = useNavigate()
  const { usuario, estaAutenticado, esAdministrador, cerrarSesion } = usarAutenticacion()
  const { reiniciarEvaluacion } = usarEvaluacion()
  const elementosNavegacion = [
    { destino: "/", etiqueta: "Inicio", exacto: true },
    { destino: "/historial", etiqueta: "Historial", icono: Historial, exacto: false },
    ...(estaAutenticado
      ? [
          { destino: "/test", etiqueta: "Evaluación", icono: ListaPortapapeles, exacto: false },
        ]
      : []),
    ...(esAdministrador
      ? [{ destino: "/administracion", etiqueta: "Administración", icono: EscudoVerificado, exacto: false }]
      : []),
  ]

  const salir = () => {
    cerrarSesion()
    reiniciarEvaluacion()
    navegar("/")
  }

  return (
    <div className="flex min-h-screen flex-col">
      <a
        href="#contenido-principal"
        className="fixed left-4 top-3 z-50 -translate-y-20 rounded-md bg-primary px-4 py-2 text-sm font-semibold text-primary-foreground shadow-lg focus:translate-y-0"
      >
        Ir al contenido principal
      </a>

      <header className="border-b bg-card/90 backdrop-blur-sm">
        <div className="rejilla-contenido flex min-h-16 flex-wrap items-center justify-between gap-3 py-3">
          <Link
            to="/"
            className="group inline-flex items-center gap-3 rounded-md outline-none focus-visible:ring-2 focus-visible:ring-ring"
            aria-label="Mi Ruta, ir al inicio"
          >
            <span className="flex size-10 items-center justify-center rounded-xl bg-primary text-primary-foreground shadow-sm transition-transform group-hover:-rotate-3">
              <Brujula className="size-5" aria-hidden="true" />
            </span>
            <span>
              <span className="block text-base font-bold leading-tight tracking-tight">Mi Ruta</span>
              <span className="block text-xs text-muted-foreground">Orientación académica</span>
            </span>
          </Link>

          <nav aria-label="Navegación principal" className="flex flex-wrap items-center justify-end gap-1">
            {elementosNavegacion.map(({ destino, etiqueta, icono: Icono, exacto }) => (
              <NavLink
                key={destino}
                to={destino}
                end={exacto}
                className={({ isActive: estaActivo }) =>
                  clases(
                    "inline-flex min-h-10 items-center gap-2 rounded-md px-3 py-2 text-sm font-medium text-muted-foreground outline-none transition-colors hover:bg-accent hover:text-accent-foreground focus-visible:ring-2 focus-visible:ring-ring",
                    estaActivo && "bg-secondary text-secondary-foreground",
                  )
                }
              >
                {Icono && <Icono className="size-4" aria-hidden="true" />}
                {etiqueta}
              </NavLink>
            ))}
            {!estaAutenticado ? (
              <>
                <NavLink className="inline-flex min-h-10 items-center gap-2 rounded-md px-3 py-2 text-sm font-medium text-muted-foreground hover:bg-accent" to="/iniciar-sesion"><Ingresar className="size-4" aria-hidden="true" />Ingresar</NavLink>
                <NavLink className="inline-flex min-h-10 items-center gap-2 rounded-md bg-primary px-3 py-2 text-sm font-medium text-primary-foreground" to="/registro"><AgregarUsuario className="size-4" aria-hidden="true" />Registro</NavLink>
              </>
            ) : (
              <div className="ml-1 flex items-center gap-2 border-l pl-3">
                <span className="hidden max-w-40 truncate text-xs text-muted-foreground lg:block" title={usuario?.correo}>{usuario?.nombre_completo}</span>
                <Boton type="button" variante="fantasma" tamano="pequeno" onClick={salir} aria-label="Cerrar sesión"><Salir aria-hidden="true" />Salir</Boton>
              </div>
            )}
          </nav>
        </div>
      </header>

      <main id="contenido-principal" className="flex-1 py-8 sm:py-12">
        {children}
      </main>

      <footer className="border-t bg-card/70">
        <div className="rejilla-contenido flex flex-col gap-2 py-6 text-xs leading-relaxed text-muted-foreground sm:flex-row sm:items-center sm:justify-between">
          <p>Mi Ruta · Sistema experto de orientación académica.</p>
          <p>Herramienta de apoyo; no sustituye la orientación profesional.</p>
        </div>
      </footer>
    </div>
  )
}
