import { type FormEvent, useEffect, useState } from "react"
import {
  ArrowRight as FlechaDerecha,
  BookOpenCheck as LibroVerificado,
  CheckCircle2 as CirculoVerificado,
  FileDown as ArchivoDescarga,
  Lightbulb as Bombillo,
  ShieldCheck as EscudoVerificado,
  Sparkles as Destellos,
} from "lucide-react"
import { useNavigate } from "react-router-dom"

import { Alerta, DescripcionAlerta } from "@/componentes/ui/alerta"
import { Boton } from "@/componentes/ui/boton"
import { Entrada } from "@/componentes/ui/entrada"
import { Etiqueta } from "@/componentes/ui/etiqueta"
import { Insignia } from "@/componentes/ui/insignia"
import {
  ContenidoTarjeta,
  DescripcionTarjeta,
  EncabezadoTarjeta,
  Tarjeta,
  TituloTarjeta,
} from "@/componentes/ui/tarjeta"
import { usarEvaluacion } from "@/contexto/contexto-evaluacion"
import { usarAutenticacion } from "@/contexto/contexto-autenticacion"
import { type ErroresEstudiante, validarEstudiante } from "@/lib/validacion"
import type { DatosFormularioEstudiante } from "@/tipos/api"

const nivelesEducativos = [
  "Secundaria en curso",
  "Bachillerato completado",
  "Técnico en curso",
  "Técnico completado",
  "Universidad en curso",
  "Otro",
]

const aspectosDestacados = [
  {
    icono: Bombillo,
    titulo: "Respuestas con propósito",
    descripcion: "Exploraremos tus intereses, habilidades y materias favoritas.",
  },
  {
    icono: LibroVerificado,
    titulo: "Recomendación explicada",
    descripcion: "Verás qué respuestas aportaron más a tu resultado.",
  },
  {
    icono: ArchivoDescarga,
    titulo: "Certificado descargable",
    descripcion: "Conserva un PDF con tu recomendación y evidencias principales.",
  },
]

export function PaginaPerfil() {
  const navegar = useNavigate()
  const { estudiante, definirEstudiante, respuestas } = usarEvaluacion()
  const { usuario } = usarAutenticacion()
  const [errores, definirErrores] = useState<ErroresEstudiante>({})

  useEffect(() => {
    if (!usuario) return
    if (
      estudiante.nombre_completo !== usuario.nombre_completo ||
      estudiante.correo !== usuario.correo
    ) {
      definirEstudiante({
        ...estudiante,
        nombre_completo: usuario.nombre_completo,
        correo: usuario.correo,
      })
    }
  }, [definirEstudiante, estudiante, usuario])

  const actualizarCampo = (campo: keyof DatosFormularioEstudiante, valor: string) => {
    definirEstudiante({ ...estudiante, [campo]: valor })
    if (errores[campo]) {
      definirErrores((actuales) => ({ ...actuales, [campo]: undefined }))
    }
  }

  const enviarFormulario = (evento: FormEvent<HTMLFormElement>) => {
    evento.preventDefault()
    const erroresSiguientes = validarEstudiante(estudiante)
    definirErrores(erroresSiguientes)

    if (Object.keys(erroresSiguientes).length > 0) {
      const primerCampoInvalido = Object.keys(erroresSiguientes)[0]
      document.getElementById(primerCampoInvalido)?.focus()
      return
    }

    navegar("/evaluacion")
  }

  const cantidadRespondida = Object.keys(respuestas).length

  return (
    <div className="rejilla-contenido">
      <div className="grid items-start gap-8 lg:grid-cols-[1.05fr_0.95fr] lg:gap-12">
        <section className="pt-2 lg:sticky lg:top-8" aria-labelledby="bienvenida-titulo">
          <Insignia variante="secundaria" className="mb-5">
            <Destellos className="size-3.5" aria-hidden="true" />
            Tu exploración comienza aquí
          </Insignia>
          <h1
            id="bienvenida-titulo"
            className="texto-equilibrado text-4xl font-bold tracking-tight sm:text-5xl"
          >
            Encuentra una ruta tecnológica que conecte contigo.
          </h1>
          <p className="mt-5 max-w-2xl text-lg leading-relaxed text-muted-foreground">
            Mi Ruta usa reglas claras para relacionar tus preferencias con las áreas académicas
            configuradas por el equipo de orientación.
          </p>

          <div className="mt-8 grid gap-4 sm:grid-cols-3 lg:grid-cols-1">
            {aspectosDestacados.map(({ icono: Icono, titulo, descripcion }) => (
              <div key={titulo} className="flex gap-3 rounded-lg border bg-card/70 p-4">
                <span className="flex size-9 shrink-0 items-center justify-center rounded-lg bg-secondary text-primary">
                  <Icono className="size-4" aria-hidden="true" />
                </span>
                <div>
                  <h2 className="text-sm font-semibold">{titulo}</h2>
                  <p className="mt-1 text-sm leading-relaxed text-muted-foreground">{descripcion}</p>
                </div>
              </div>
            ))}
          </div>

          <Alerta variante="informativa" className="mt-6">
            <EscudoVerificado aria-hidden="true" />
            <DescripcionAlerta>
              Esta evaluación es una herramienta de apoyo académico. No diagnostica aptitudes ni
              reemplaza la conversación con un orientador profesional.
            </DescripcionAlerta>
          </Alerta>
        </section>

        <Tarjeta className="overflow-hidden">
          <div className="h-1.5 bg-primary" aria-hidden="true" />
          <EncabezadoTarjeta className="pb-5">
            <div className="mb-1 flex items-center justify-between gap-3">
              <Insignia variante="contorno">Paso 1 de 2</Insignia>
              {cantidadRespondida > 0 && (
                <span className="inline-flex items-center gap-1.5 text-xs font-medium text-primary">
                  <CirculoVerificado className="size-3.5" aria-hidden="true" />
                  {cantidadRespondida} respuestas guardadas
                </span>
              )}
            </div>
            <TituloTarjeta className="text-2xl">Cuéntanos sobre ti</TituloTarjeta>
            <DescripcionTarjeta>
              El nombre y correo provienen de tu cuenta. Puedes completar los datos académicos
              opcionales antes de iniciar.
            </DescripcionTarjeta>
          </EncabezadoTarjeta>

          <ContenidoTarjeta>
            <form className="space-y-5" onSubmit={enviarFormulario} noValidate>
              <div className="space-y-2">
                <Etiqueta htmlFor="nombre_completo">
                  Nombre completo <span className="text-destructive">*</span>
                </Etiqueta>
                <Entrada
                  id="nombre_completo"
                  name="nombre_completo"
                  autoComplete="name"
                  maxLength={120}
                  value={estudiante.nombre_completo}
                  readOnly
                  aria-invalid={Boolean(errores.nombre_completo)}
                  aria-describedby={
                    errores.nombre_completo ? "nombre_completo-error" : "nombre_completo-ayuda"
                  }
                  placeholder="Ej. Ana López"
                />
                {errores.nombre_completo ? (
                  <p id="nombre_completo-error" className="text-xs font-medium text-destructive">
                    {errores.nombre_completo}
                  </p>
                ) : (
                  <p id="nombre_completo-ayuda" className="text-xs text-muted-foreground">
                    Aparecerá de esta forma en el certificado.
                  </p>
                )}
              </div>

              <div className="grid gap-5 sm:grid-cols-2">
                <div className="space-y-2">
                  <Etiqueta htmlFor="correo">
                    Correo electrónico{" "}
                    <span className="font-normal text-muted-foreground">(opcional)</span>
                  </Etiqueta>
                  <Entrada
                    id="correo"
                    name="correo"
                    type="email"
                    autoComplete="email"
                  value={estudiante.correo}
                  readOnly
                    aria-invalid={Boolean(errores.correo)}
                    aria-describedby={errores.correo ? "correo-error" : undefined}
                    placeholder="ana@correo.com"
                  />
                  {errores.correo && (
                    <p id="correo-error" className="text-xs font-medium text-destructive">
                      {errores.correo}
                    </p>
                  )}
                </div>

                <div className="space-y-2">
                  <Etiqueta htmlFor="edad">
                    Edad <span className="font-normal text-muted-foreground">(opcional)</span>
                  </Etiqueta>
                  <Entrada
                    id="edad"
                    name="edad"
                    type="number"
                    inputMode="numeric"
                    min={10}
                    max={100}
                    value={estudiante.edad}
                    onChange={(evento) => actualizarCampo("edad", evento.target.value)}
                    aria-invalid={Boolean(errores.edad)}
                    aria-describedby={errores.edad ? "edad-error" : undefined}
                    placeholder="Ej. 17"
                  />
                  {errores.edad && (
                    <p id="edad-error" className="text-xs font-medium text-destructive">
                      {errores.edad}
                    </p>
                  )}
                </div>
              </div>

              <div className="space-y-2">
                <Etiqueta htmlFor="nivel_educativo">
                  Nivel educativo{" "}
                  <span className="font-normal text-muted-foreground">(opcional)</span>
                </Etiqueta>
                <select
                  id="nivel_educativo"
                  name="nivel_educativo"
                  className="flex h-10 w-full rounded-md border border-input bg-card px-3 py-2 text-sm text-foreground shadow-sm outline-none transition-colors focus-visible:border-ring focus-visible:ring-2 focus-visible:ring-ring/25"
                  value={estudiante.nivel_educativo}
                  onChange={(evento) => actualizarCampo("nivel_educativo", evento.target.value)}
                >
                  <option value="">Selecciona una opción</option>
                  {nivelesEducativos.map((nivel) => (
                    <option key={nivel} value={nivel}>
                      {nivel}
                    </option>
                  ))}
                </select>
              </div>

              <Boton type="submit" tamano="grande" className="w-full sm:w-auto">
                {cantidadRespondida > 0 ? "Continuar evaluación" : "Comenzar evaluación"}
                <FlechaDerecha aria-hidden="true" />
              </Boton>
            </form>
          </ContenidoTarjeta>
        </Tarjeta>
      </div>
    </div>
  )
}
