import { useEffect, useMemo, useState } from "react"
import {
  ArrowLeft as FlechaIzquierda,
  Award as Premio,
  BarChart3 as GraficoBarras,
  BookOpenCheck as LibroVerificado,
  CalendarDays as Calendario,
  Download as Descargar,
  FileBadge as ArchivoInsignia,
  Lightbulb as Bombillo,
  ListChecks as ListaVerificacion,
  RefreshCw as Recargar,
  Scale as Balanza,
  Sparkles as Destellos,
  Target as Objetivo,
} from "lucide-react"
import { Link, useNavigate, useParams } from "react-router-dom"

import { CargandoPagina, EstadoError } from "@/componentes/estado-pagina"
import { Alerta, DescripcionAlerta, TituloAlerta } from "@/componentes/ui/alerta"
import { Boton } from "@/componentes/ui/boton"
import { Insignia } from "@/componentes/ui/insignia"
import {
  ContenidoTarjeta,
  DescripcionTarjeta,
  EncabezadoTarjeta,
  Tarjeta,
  TituloTarjeta,
} from "@/componentes/ui/tarjeta"
import { usarEvaluacion } from "@/contexto/contexto-evaluacion"
import { api, obtenerMensajeError } from "@/lib/api"
import { clases, colorCarreraSeguro, formatearAfinidad, formatearFecha } from "@/lib/utilidades"
import type { ResultadoEvaluacion } from "@/tipos/api"

const etiquetasCategorias: Record<string, string> = {
  intereses: "Intereses",
  habilidades: "Habilidades",
  materias: "Materias favoritas",
}

export function PaginaResultado() {
  const { codigo = "" } = useParams<{ codigo: string }>()
  const navegar = useNavigate()
  const { ultimoResultado, definirUltimoResultado, reiniciarEvaluacion } = usarEvaluacion()
  const resultadoGuardado = ultimoResultado?.codigo === codigo ? ultimoResultado : null
  const [resultado, definirResultado] = useState<ResultadoEvaluacion | null>(resultadoGuardado)
  const [cargando, definirCargando] = useState(!resultadoGuardado)
  const [mensajeError, definirMensajeError] = useState<string | null>(null)
  const [intentoCarga, definirIntentoCarga] = useState(0)
  const [descargando, definirDescargando] = useState(false)

  useEffect(() => {
    if (!codigo) return
    const controlador = new AbortController()
    if (!resultadoGuardado) definirCargando(true)
    definirMensajeError(null)

    api
      .obtenerEvaluacion(codigo, controlador.signal)
      .then((datos) => {
        definirResultado(datos)
        definirUltimoResultado(datos)
      })
      .catch((error: unknown) => {
        if (error instanceof DOMException && error.name === "AbortError") return
        if (!resultadoGuardado) definirMensajeError(obtenerMensajeError(error))
      })
      .finally(() => {
        if (!controlador.signal.aborted) definirCargando(false)
      })

    return () => controlador.abort()
  }, [codigo, definirUltimoResultado, intentoCarga])

  const clasificacionOrdenada = useMemo(
    () =>
      [...(resultado?.clasificacion ?? [])].sort(
        (primerElemento, segundoElemento) => primerElemento.posicion - segundoElemento.posicion,
      ),
    [resultado?.clasificacion],
  )

  const comenzarOtraConsulta = () => {
    reiniciarEvaluacion()
    navegar("/test")
  }

  const descargarCertificado = async () => {
    definirDescargando(true)
    try {
      const archivo = await api.descargarCertificado(resultado!.codigo)
      const direccion = URL.createObjectURL(archivo)
      const enlace = document.createElement("a")
      enlace.href = direccion
      enlace.download = `certificado-${resultado!.codigo}.pdf`
      enlace.click()
      URL.revokeObjectURL(direccion)
    } catch (error) {
      definirMensajeError(obtenerMensajeError(error))
    } finally {
      definirDescargando(false)
    }
  }

  if (cargando && !resultado) return <CargandoPagina etiqueta="Cargando resultado…" />

  if (mensajeError || !resultado) {
    return (
      <EstadoError
        titulo="No pudimos abrir este resultado"
        mensaje={mensajeError || "El resultado solicitado no está disponible."}
        alReintentar={() => definirIntentoCarga((actual) => actual + 1)}
      />
    )
  }

  const { recomendacion } = resultado
  const { carrera } = recomendacion
  const colorCarrera = colorCarreraSeguro(carrera.color)

  return (
    <div className="rejilla-contenido">
      <div className="mb-6 flex flex-wrap items-start justify-between gap-4">
        <div>
          <Insignia variante="secundaria" className="mb-3">
            <Premio className="size-3.5" aria-hidden="true" />
            Evaluación completada
          </Insignia>
          <h1 className="text-3xl font-bold tracking-tight sm:text-4xl">Tu recomendación</h1>
          <p className="mt-2 flex flex-wrap items-center gap-x-3 gap-y-1 text-sm text-muted-foreground">
            <span>{resultado.estudiante.nombre_completo}</span>
            <span aria-hidden="true">·</span>
            <span className="inline-flex items-center gap-1.5">
              <Calendario className="size-3.5" aria-hidden="true" />
              {formatearFecha(resultado.fecha_creacion, true)}
            </span>
            <span aria-hidden="true">·</span>
            <span className="font-mono text-xs">{resultado.codigo}</span>
          </p>
        </div>
        <Boton comoHijo variante="fantasma" tamano="pequeno">
          <Link to="/historial">
            <FlechaIzquierda aria-hidden="true" />
            Ver historial
          </Link>
        </Boton>
      </div>

      <Tarjeta className="overflow-hidden" style={{ borderTopColor: colorCarrera, borderTopWidth: 5 }}>
        <ContenidoTarjeta className="grid gap-7 p-6 sm:p-8 lg:grid-cols-[1fr_auto] lg:items-center">
          <div>
            <div className="mb-4 flex flex-wrap items-center gap-2">
              <Insignia variante="contorno">
                <Destellos className="size-3.5" aria-hidden="true" />
                Mejor coincidencia
              </Insignia>
              {resultado.es_empate && (
                <Insignia variante="aviso">
                  <Balanza className="size-3.5" aria-hidden="true" />
                  Afinidades principales compartidas
                </Insignia>
              )}
            </div>
            <h2 className="texto-equilibrado text-3xl font-bold tracking-tight sm:text-4xl">
              {carrera.nombre}
            </h2>
            <p className="mt-3 max-w-3xl text-base leading-relaxed text-muted-foreground">
              {carrera.descripcion_breve}
            </p>
            <p className="mt-5 max-w-3xl leading-relaxed">{recomendacion.explicacion}</p>
          </div>

          <div className="flex min-w-44 flex-col items-center rounded-xl bg-muted/50 px-7 py-6 text-center">
            <span className="text-5xl font-bold tracking-tight" style={{ color: colorCarrera }}>
              {formatearAfinidad(recomendacion.afinidad)}
            </span>
            <span className="mt-2 text-sm font-semibold">Afinidad orientativa</span>
            <span className="mt-1 max-w-40 text-xs leading-relaxed text-muted-foreground">
              Coincidencia con tus respuestas, no una medida de capacidad.
            </span>
          </div>
        </ContenidoTarjeta>
      </Tarjeta>

      {resultado.es_empate && resultado.carreras_empatadas.length > 0 && (
        <Alerta variante="aviso" className="mt-5">
          <Balanza aria-hidden="true" />
          <div>
            <TituloAlerta>Tu perfil conecta de forma similar con varias rutas</TituloAlerta>
            <DescripcionAlerta>
              <p className="mb-3">
                El sistema aplicó un criterio estable para mostrar una primero. Estas afinidades
                principales quedaron compartidas:
              </p>
              <div className="flex flex-wrap gap-2">
                {resultado.carreras_empatadas.map((carreraEmpatada) => {
                  const posicion = clasificacionOrdenada.find(
                    (elemento) => elemento.carrera.slug === carreraEmpatada.slug,
                  )
                  return (
                    <Insignia key={carreraEmpatada.slug} variante="contorno">
                      {carreraEmpatada.nombre}: {formatearAfinidad(posicion?.afinidad ?? recomendacion.afinidad)}
                    </Insignia>
                  )
                })}
              </div>
            </DescripcionAlerta>
          </div>
        </Alerta>
      )}

      <div className="mt-6 grid gap-6 lg:grid-cols-[1.05fr_0.95fr]">
        <Tarjeta>
          <EncabezadoTarjeta>
            <div className="flex items-center gap-2">
              <span className="flex size-9 items-center justify-center rounded-lg bg-secondary text-primary">
                <Objetivo className="size-4" aria-hidden="true" />
              </span>
              <div>
                <TituloTarjeta>¿Qué sustentó esta recomendación?</TituloTarjeta>
                <DescripcionTarjeta>Las reglas con mayor aporte al resultado.</DescripcionTarjeta>
              </div>
            </div>
          </EncabezadoTarjeta>
          <ContenidoTarjeta>
            {recomendacion.evidencias.length > 0 ? (
              <ol className="space-y-3">
                {recomendacion.evidencias.map((evidencia, indice) => (
                  <li key={`${evidencia.categoria}-${indice}`} className="rounded-lg border bg-muted/25 p-4">
                    <div className="mb-2 flex items-center justify-between gap-3">
                      <div className="flex flex-wrap gap-2">
                        <Insignia variante="secundaria" className="capitalize">
                          {etiquetasCategorias[evidencia.categoria] || evidencia.categoria}
                        </Insignia>
                        {resultado.es_empate && evidencia.carrera && (
                          <Insignia variante="contorno">{evidencia.carrera.nombre}</Insignia>
                        )}
                      </div>
                      <span className="text-xs font-semibold text-primary">
                        +{evidencia.puntos} {evidencia.puntos === 1 ? "punto" : "puntos"}
                      </span>
                    </div>
                    <p className="text-sm leading-relaxed">{evidencia.razon}</p>
                  </li>
                ))}
              </ol>
            ) : (
              <p className="text-sm text-muted-foreground">
                No hay evidencias detalladas disponibles para esta evaluación.
              </p>
            )}
          </ContenidoTarjeta>
        </Tarjeta>

        <Tarjeta>
          <EncabezadoTarjeta>
            <div className="flex items-center gap-2">
              <span className="flex size-9 items-center justify-center rounded-lg bg-secondary text-primary">
                <GraficoBarras className="size-4" aria-hidden="true" />
              </span>
              <div>
                <TituloTarjeta>Clasificación de afinidades</TituloTarjeta>
                <DescripcionTarjeta>Comparación orientativa entre las cuatro áreas.</DescripcionTarjeta>
              </div>
            </div>
          </EncabezadoTarjeta>
          <ContenidoTarjeta className="space-y-5">
            {clasificacionOrdenada.map((elemento) => {
              const color = colorCarreraSeguro(elemento.carrera.color)
              const ancho = Math.min(100, Math.max(0, elemento.afinidad))
              return (
                <div key={elemento.carrera.slug}>
                  <div className="mb-2 flex items-center justify-between gap-3 text-sm">
                    <span className="flex min-w-0 items-center gap-2 font-medium">
                      <span
                        className="size-2.5 shrink-0 rounded-full"
                        style={{ backgroundColor: color }}
                        aria-hidden="true"
                      />
                      <span className="truncate">
                        {elemento.posicion}. {elemento.carrera.nombre}
                      </span>
                    </span>
                    <span className="font-semibold">{formatearAfinidad(elemento.afinidad)}</span>
                  </div>
                  <div className="h-2 overflow-hidden rounded-full bg-muted" aria-hidden="true">
                    <div
                      className="h-full rounded-full"
                      style={{ width: `${ancho}%`, backgroundColor: color }}
                    />
                  </div>
                </div>
              )
            })}
          </ContenidoTarjeta>
        </Tarjeta>
      </div>

      <div className="mt-6 grid gap-6 md:grid-cols-2">
        <Tarjeta>
          <EncabezadoTarjeta>
            <div className="flex items-center gap-2">
              <Bombillo className="size-5 text-primary" aria-hidden="true" />
              <TituloTarjeta>Habilidades relacionadas</TituloTarjeta>
            </div>
            <DescripcionTarjeta>
              Capacidades que suelen aportar en esta ruta y que puedes seguir desarrollando.
            </DescripcionTarjeta>
          </EncabezadoTarjeta>
          <ContenidoTarjeta className="flex flex-wrap gap-2">
            {carrera.habilidades.map((habilidad) => (
              <Insignia key={habilidad} variante="secundaria" className="px-3 py-1">
                {habilidad}
              </Insignia>
            ))}
          </ContenidoTarjeta>
        </Tarjeta>

        <Tarjeta>
          <EncabezadoTarjeta>
            <div className="flex items-center gap-2">
              <ListaVerificacion className="size-5 text-primary" aria-hidden="true" />
              <TituloTarjeta>Próximos pasos sugeridos</TituloTarjeta>
            </div>
            <DescripcionTarjeta>Ideas prácticas para explorar esta recomendación.</DescripcionTarjeta>
          </EncabezadoTarjeta>
          <ContenidoTarjeta>
            <ol className="space-y-3">
              {carrera.proximos_pasos.map((paso, indice) => (
                <li key={paso} className="flex gap-3 text-sm leading-relaxed">
                  <span className="flex size-6 shrink-0 items-center justify-center rounded-full bg-secondary text-xs font-bold text-primary">
                    {indice + 1}
                  </span>
                  <span>{paso}</span>
                </li>
              ))}
            </ol>
          </ContenidoTarjeta>
        </Tarjeta>
      </div>

      <Tarjeta className="mt-6 bg-secondary/35">
        <ContenidoTarjeta className="flex flex-col items-start justify-between gap-5 p-6 sm:flex-row sm:items-center">
          <div className="flex gap-3">
            <span className="flex size-11 shrink-0 items-center justify-center rounded-lg bg-card text-primary shadow-sm">
              <ArchivoInsignia className="size-5" aria-hidden="true" />
            </span>
            <div>
              <h2 className="font-semibold">Conserva tu resultado</h2>
              <p className="mt-1 max-w-xl text-sm leading-relaxed text-muted-foreground">
                Descarga el certificado PDF o inicia una evaluación nueva con respuestas diferentes.
              </p>
            </div>
          </div>
          <div className="flex w-full flex-col gap-3 sm:w-auto sm:flex-row">
            <Boton
              type="button"
              variante="contorno"
              className="bg-card"
              onClick={descargarCertificado}
              disabled={descargando}
            >
              <Descargar aria-hidden="true" />
              {descargando ? "Preparando PDF…" : "Descargar certificado"}
            </Boton>
            <Boton type="button" onClick={comenzarOtraConsulta}>
              <Recargar aria-hidden="true" />
              Nueva consulta
            </Boton>
          </div>
        </ContenidoTarjeta>
      </Tarjeta>

      <Alerta variante="informativa" className="mt-5">
        <LibroVerificado aria-hidden="true" />
        <DescripcionAlerta>
          {resultado.aviso ||
            "Esta recomendación es una herramienta de apoyo y no sustituye la orientación académica profesional."}
        </DescripcionAlerta>
      </Alerta>
    </div>
  )
}
