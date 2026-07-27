import {
  ArrowRight as FlechaDerecha,
  BookOpenCheck as LibroVerificado,
  FileBadge as ArchivoInsignia,
  History as Historial,
  ShieldCheck as EscudoVerificado,
  Sparkles as Destellos,
} from "lucide-react"
import { Link } from "react-router-dom"

import { Boton } from "@/componentes/ui/boton"
import { Insignia } from "@/componentes/ui/insignia"
import { ContenidoTarjeta, Tarjeta } from "@/componentes/ui/tarjeta"
import { usarAutenticacion } from "@/contexto/contexto-autenticacion"

const beneficios = [
  {
    icono: LibroVerificado,
    titulo: "Evaluación explicable",
    descripcion: "Relaciona intereses, habilidades y materias mediante reglas claras.",
  },
  {
    icono: Historial,
    titulo: "Historial privado",
    descripcion: "Cada usuario consulta exclusivamente sus propias evaluaciones.",
  },
  {
    icono: ArchivoInsignia,
    titulo: "Certificado PDF",
    descripcion: "Cada resultado puede conservarse como un certificado descargable.",
  },
]

export function PaginaInicio() {
  const { estaAutenticado, esAdministrador } = usarAutenticacion()
  const destino = esAdministrador ? "/administracion" : estaAutenticado ? "/test" : "/iniciar-sesion"

  return (
    <div className="rejilla-contenido">
      <section className="mx-auto max-w-4xl py-8 text-center sm:py-14">
        <Insignia variante="secundaria" className="mb-5">
          <Destellos className="size-3.5" aria-hidden="true" />
          Orientación académica basada en reglas
        </Insignia>
        <h1 className="texto-equilibrado text-4xl font-bold tracking-tight sm:text-6xl">
          Descubre rutas tecnológicas que conecten con tus intereses.
        </h1>
        <p className="mx-auto mt-6 max-w-2xl text-lg leading-relaxed text-muted-foreground">
          Mi Ruta analiza tus preferencias y presenta una recomendación comprensible, sus
          evidencias y alternativas. Inicia sesión para realizar el test y consultar tu historial.
        </p>
        <div className="mt-8 flex flex-col justify-center gap-3 sm:flex-row">
          <Boton comoHijo tamano="grande">
            <Link to={destino}>
              {esAdministrador ? "Abrir administración" : estaAutenticado ? "Realizar evaluación" : "Iniciar sesión"}
              <FlechaDerecha aria-hidden="true" />
            </Link>
          </Boton>
          {!estaAutenticado && (
            <Boton comoHijo tamano="grande" variante="contorno">
              <Link to="/registro">Crear una cuenta</Link>
            </Boton>
          )}
        </div>
      </section>

      <section className="grid gap-4 pb-8 md:grid-cols-3" aria-label="Resumen de funciones">
        {beneficios.map(({ icono: Icono, titulo, descripcion }) => (
          <Tarjeta key={titulo}>
            <ContenidoTarjeta className="p-6">
              <span className="flex size-11 items-center justify-center rounded-xl bg-secondary text-primary">
                <Icono className="size-5" aria-hidden="true" />
              </span>
              <h2 className="mt-4 font-semibold">{titulo}</h2>
              <p className="mt-2 text-sm leading-relaxed text-muted-foreground">{descripcion}</p>
            </ContenidoTarjeta>
          </Tarjeta>
        ))}
      </section>

      <div className="mb-8 flex items-start gap-3 rounded-xl border bg-card p-5 text-sm text-muted-foreground">
        <EscudoVerificado className="mt-0.5 size-5 shrink-0 text-primary" aria-hidden="true" />
        <p>
          Los visitantes sin sesión solo pueden consultar este resumen. El cuestionario, los
          resultados, los certificados y el historial requieren autenticación.
        </p>
      </div>
    </div>
  )
}
