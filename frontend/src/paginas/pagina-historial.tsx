import { useEffect, useState } from "react"
import {
  ArrowLeft as FlechaIzquierda,
  ArrowRight as FlechaDerecha,
  CalendarClock as CalendarioReloj,
  ClipboardCheck as PortapapelesVerificado,
  ExternalLink as EnlaceExterno,
  Gauge as Indicador,
  ListRestart as ReiniciarLista,
  Plus as Suma,
} from "lucide-react"
import { Link } from "react-router-dom"

import { CargandoPagina, EstadoError, EstadoVacio } from "@/componentes/estado-pagina"
import { Boton } from "@/componentes/ui/boton"
import { Insignia } from "@/componentes/ui/insignia"
import {
  ContenidoTarjeta,
  DescripcionTarjeta,
  EncabezadoTarjeta,
  Tarjeta,
  TituloTarjeta,
} from "@/componentes/ui/tarjeta"
import {
  CabeceraTabla,
  CeldaTabla,
  CuerpoTabla,
  EncabezadoTabla,
  FilaTabla,
  Tabla,
} from "@/componentes/ui/tabla"
import { usarEvaluacion } from "@/contexto/contexto-evaluacion"
import { usarAutenticacion } from "@/contexto/contexto-autenticacion"
import { api, obtenerMensajeError } from "@/lib/api"
import { colorCarreraSeguro, formatearAfinidad, formatearFecha } from "@/lib/utilidades"
import type { DatosHistorial, DatosHistorialPublico, Estadisticas } from "@/tipos/api"

export function PaginaHistorial() {
  const { reiniciarEvaluacion } = usarEvaluacion()
  const { esAdministrador, estaAutenticado, cargandoSesion } = usarAutenticacion()
  const [historial, definirHistorial] = useState<DatosHistorial | null>(null)
  const [historialPublico, definirHistorialPublico] = useState<DatosHistorialPublico | null>(null)
  const [estadisticas, definirEstadisticas] = useState<Estadisticas | null>(null)
  const [paginaActual, definirPaginaActual] = useState(1)
  const [cargando, definirCargando] = useState(true)
  const [mensajeError, definirMensajeError] = useState<string | null>(null)
  const [intentoCarga, definirIntentoCarga] = useState(0)

  useEffect(() => {
    if (cargandoSesion) return
    const controlador = new AbortController()
    definirCargando(true)
    definirMensajeError(null)

    const carga = estaAutenticado
      ? Promise.all([
          api.obtenerHistorial(paginaActual, 20, controlador.signal),
          api.obtenerEstadisticas(controlador.signal),
        ]).then(([datosHistorial, datosEstadisticas]) => {
          definirHistorial(datosHistorial)
          definirHistorialPublico(null)
          definirEstadisticas(datosEstadisticas)
        })
      : Promise.all([
          api.obtenerHistorialPublico(paginaActual, 20, controlador.signal),
          api.obtenerEstadisticasPublicas(controlador.signal),
        ]).then(([datosHistorial, datosEstadisticas]) => {
          definirHistorialPublico(datosHistorial)
          definirHistorial(null)
          definirEstadisticas(datosEstadisticas)
        })

    carga
      .catch((error: unknown) => {
        if (error instanceof DOMException && error.name === "AbortError") return
        definirMensajeError(obtenerMensajeError(error))
      })
      .finally(() => {
        if (!controlador.signal.aborted) definirCargando(false)
      })

    return () => controlador.abort()
  }, [cargandoSesion, estaAutenticado, intentoCarga, paginaActual])

  if ((cargandoSesion || cargando) && !historial && !historialPublico) {
    return <CargandoPagina etiqueta="Cargando historial…" />
  }

  if (mensajeError && !historial && !historialPublico) {
    return (
      <EstadoError
        titulo="No pudimos abrir el historial"
        mensaje={mensajeError}
        alReintentar={() => definirIntentoCarga((actual) => actual + 1)}
      />
    )
  }

  const elementos = historial?.elementos ?? []
  const elementosPublicos = historialPublico?.elementos ?? []
  const paginacion = historial?.paginacion ?? historialPublico?.paginacion

  return (
    <div className="rejilla-contenido">
      <div className="mb-7 flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
        <div>
          <Insignia variante="secundaria" className="mb-3">
            <ReiniciarLista className="size-3.5" aria-hidden="true" />
            Consultas guardadas
          </Insignia>
          <h1 className="text-3xl font-bold tracking-tight sm:text-4xl">Historial de evaluaciones</h1>
          <p className="mt-2 max-w-2xl text-sm leading-relaxed text-muted-foreground">
            {!estaAutenticado
              ? "Consulta un resumen anónimo de las evaluaciones realizadas. Los datos personales y resultados individuales permanecen privados."
              : esAdministrador
              ? "Consulta las evaluaciones de todos los usuarios y la distribución global de resultados."
              : "Revisa exclusivamente tus evaluaciones anteriores y la distribución de tus resultados."}
          </p>
        </div>
        <Boton comoHijo>
          <Link to={estaAutenticado ? "/test" : "/iniciar-sesion"} onClick={reiniciarEvaluacion}>
            <Suma aria-hidden="true" />
            {estaAutenticado ? "Nueva evaluación" : "Ingresar para evaluar"}
          </Link>
        </Boton>
      </div>

      {mensajeError && (
        <div className="mb-5">
          <EstadoError
            titulo="No pudimos actualizar los datos"
            mensaje={mensajeError}
            alReintentar={() => definirIntentoCarga((actual) => actual + 1)}
          />
        </div>
      )}

      <section aria-labelledby="resumen-titulo">
        <h2 id="resumen-titulo" className="sr-only">
          Resumen del historial
        </h2>
        <div className="grid gap-4 sm:grid-cols-3">
          <Tarjeta>
            <ContenidoTarjeta className="flex items-center gap-4 p-5">
              <span className="flex size-11 shrink-0 items-center justify-center rounded-lg bg-secondary text-primary">
                <PortapapelesVerificado className="size-5" aria-hidden="true" />
              </span>
              <div>
                <p className="text-xs font-semibold uppercase tracking-wide text-muted-foreground">
                  Evaluaciones
                </p>
                <p className="mt-1 text-2xl font-bold">{estadisticas?.total_evaluaciones ?? 0}</p>
              </div>
            </ContenidoTarjeta>
          </Tarjeta>

          <Tarjeta>
            <ContenidoTarjeta className="flex items-center gap-4 p-5">
              <span className="flex size-11 shrink-0 items-center justify-center rounded-lg bg-secondary text-primary">
                <Indicador className="size-5" aria-hidden="true" />
              </span>
              <div>
                <p className="text-xs font-semibold uppercase tracking-wide text-muted-foreground">
                  Afinidad media
                </p>
                <p className="mt-1 text-2xl font-bold">
                  {formatearAfinidad(estadisticas?.afinidad_promedio ?? 0)}
                </p>
              </div>
            </ContenidoTarjeta>
          </Tarjeta>

          <Tarjeta>
            <ContenidoTarjeta className="flex items-center gap-4 p-5">
              <span className="flex size-11 shrink-0 items-center justify-center rounded-lg bg-secondary text-primary">
                <CalendarioReloj className="size-5" aria-hidden="true" />
              </span>
              <div className="min-w-0">
                <p className="text-xs font-semibold uppercase tracking-wide text-muted-foreground">
                  Consulta más reciente
                </p>
                <p className="mt-1 truncate text-base font-bold">
                  {formatearFecha(estadisticas?.ultima_fecha)}
                </p>
              </div>
            </ContenidoTarjeta>
          </Tarjeta>
        </div>
        <p className="mt-2 text-xs text-muted-foreground">
          La afinidad resume coincidencias con respuestas; no representa capacidad ni probabilidad de éxito.
        </p>
      </section>

      <Tarjeta className="mt-6">
        <EncabezadoTarjeta>
          <TituloTarjeta>Distribución por recomendación</TituloTarjeta>
          <DescripcionTarjeta>
            Porcentaje de evaluaciones donde cada área alcanzó el puntaje superior; un empate cuenta
            para todas las áreas involucradas.
          </DescripcionTarjeta>
        </EncabezadoTarjeta>
        <ContenidoTarjeta>
          {estadisticas && estadisticas.por_carrera.length > 0 ? (
            <div className="grid gap-x-8 gap-y-5 sm:grid-cols-2">
              {estadisticas.por_carrera.map((elemento) => {
                const color = colorCarreraSeguro(elemento.carrera.color)
                const ancho = Math.min(100, Math.max(0, elemento.porcentaje))
                return (
                  <div key={elemento.carrera.slug}>
                    <div className="mb-2 flex items-center justify-between gap-3 text-sm">
                      <span className="flex min-w-0 items-center gap-2 font-medium">
                        <span
                          className="size-2.5 shrink-0 rounded-full"
                          style={{ backgroundColor: color }}
                          aria-hidden="true"
                        />
                        <span className="truncate">{elemento.carrera.nombre}</span>
                      </span>
                      <span className="shrink-0 text-muted-foreground">
                        {elemento.cantidad} · {Math.round(elemento.porcentaje)}%
                      </span>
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
            </div>
          ) : (
            <p className="text-sm text-muted-foreground">
              La distribución aparecerá cuando exista al menos una evaluación.
            </p>
          )}
        </ContenidoTarjeta>
      </Tarjeta>

      <Tarjeta className="mt-6 overflow-hidden">
        <EncabezadoTarjeta className="border-b">
          <TituloTarjeta>Evaluaciones recientes</TituloTarjeta>
          <DescripcionTarjeta>
            {estaAutenticado
              ? "Abre cualquier registro para ver evidencias, clasificación y certificado."
              : "Vista anónima: solo se muestran la fecha, la recomendación y la afinidad."}
          </DescripcionTarjeta>
        </EncabezadoTarjeta>

        {(estaAutenticado ? elementos.length : elementosPublicos.length) === 0 ? (
          <ContenidoTarjeta className="p-6">
            <EstadoVacio
              titulo="Todavía no hay evaluaciones"
              descripcion={estaAutenticado
                ? "Completa el cuestionario para que tu primera consulta aparezca aquí."
                : "El resumen aparecerá cuando exista al menos una evaluación completa."}
              accion={
                <Boton comoHijo>
                  <Link to={estaAutenticado ? "/test" : "/iniciar-sesion"} onClick={reiniciarEvaluacion}>
                    {estaAutenticado ? "Comenzar evaluación" : "Iniciar sesión"}
                  </Link>
                </Boton>
              }
            />
          </ContenidoTarjeta>
        ) : (
          <>
            {estaAutenticado ? (
            <Tabla className="min-w-[760px]">
              <EncabezadoTabla>
                <FilaTabla>
                  <CabeceraTabla>Fecha</CabeceraTabla>
                  <CabeceraTabla>Estudiante</CabeceraTabla>
                  <CabeceraTabla>Recomendación</CabeceraTabla>
                  <CabeceraTabla>Afinidad</CabeceraTabla>
                  <CabeceraTabla>Código</CabeceraTabla>
                  <CabeceraTabla className="text-right">Detalle</CabeceraTabla>
                </FilaTabla>
              </EncabezadoTabla>
              <CuerpoTabla>
                {elementos.map((elemento) => {
                  const carrera = elemento.recomendacion.carrera
                  return (
                    <FilaTabla key={elemento.codigo}>
                      <CeldaTabla className="whitespace-nowrap text-muted-foreground">
                        {formatearFecha(elemento.fecha_creacion)}
                      </CeldaTabla>
                      <CeldaTabla className="max-w-52 font-medium">
                        <span className="block truncate">{elemento.estudiante.nombre_completo}</span>
                      </CeldaTabla>
                      <CeldaTabla>
                        <span className="flex flex-wrap items-center gap-2 font-medium">
                          <span
                            className="size-2.5 shrink-0 rounded-full"
                            style={{ backgroundColor: colorCarreraSeguro(carrera.color) }}
                            aria-hidden="true"
                          />
                          {carrera.nombre}
                        </span>
                      </CeldaTabla>
                      <CeldaTabla>{formatearAfinidad(elemento.recomendacion.afinidad)}</CeldaTabla>
                      <CeldaTabla>
                        <code className="rounded bg-muted px-2 py-1 text-xs">{elemento.codigo}</code>
                      </CeldaTabla>
                      <CeldaTabla className="text-right">
                        <Boton comoHijo variante="fantasma" tamano="pequeno">
                          <Link
                            to={`/resultado/${encodeURIComponent(elemento.codigo)}`}
                            aria-label={`Abrir resultado de ${elemento.estudiante.nombre_completo}`}
                          >
                            Abrir
                            <EnlaceExterno aria-hidden="true" />
                          </Link>
                        </Boton>
                      </CeldaTabla>
                    </FilaTabla>
                  )
                })}
              </CuerpoTabla>
            </Tabla>
            ) : (
              <Tabla className="min-w-[520px]">
                <EncabezadoTabla>
                  <FilaTabla>
                    <CabeceraTabla>Fecha</CabeceraTabla>
                    <CabeceraTabla>Recomendación</CabeceraTabla>
                    <CabeceraTabla>Afinidad</CabeceraTabla>
                  </FilaTabla>
                </EncabezadoTabla>
                <CuerpoTabla>
                  {elementosPublicos.map((elemento, indice) => {
                    const carrera = elemento.recomendacion.carrera
                    return (
                      <FilaTabla key={`${elemento.fecha_creacion}-${carrera.slug}-${indice}`}>
                        <CeldaTabla className="whitespace-nowrap text-muted-foreground">
                          {formatearFecha(elemento.fecha_creacion)}
                        </CeldaTabla>
                        <CeldaTabla>
                          <span className="flex flex-wrap items-center gap-2 font-medium">
                            <span
                              className="size-2.5 shrink-0 rounded-full"
                              style={{ backgroundColor: colorCarreraSeguro(carrera.color) }}
                              aria-hidden="true"
                            />
                            {carrera.nombre}
                          </span>
                        </CeldaTabla>
                        <CeldaTabla>{formatearAfinidad(elemento.recomendacion.afinidad)}</CeldaTabla>
                      </FilaTabla>
                    )
                  })}
                </CuerpoTabla>
              </Tabla>
            )}

            {paginacion && paginacion.paginas > 1 && (
              <div className="flex flex-col items-center justify-between gap-3 border-t px-5 py-4 text-sm sm:flex-row">
                <p className="text-muted-foreground">
                  Página {paginacion.pagina} de {paginacion.paginas} · {paginacion.total} registros
                </p>
                <div className="flex gap-2">
                  <Boton
                    type="button"
                    variante="contorno"
                    tamano="pequeno"
                    disabled={paginaActual <= 1 || cargando}
                    onClick={() => definirPaginaActual((actual) => Math.max(1, actual - 1))}
                  >
                    <FlechaIzquierda aria-hidden="true" />
                    Anterior
                  </Boton>
                  <Boton
                    type="button"
                    variante="contorno"
                    tamano="pequeno"
                    disabled={paginaActual >= paginacion.paginas || cargando}
                    onClick={() =>
                      definirPaginaActual((actual) => Math.min(paginacion.paginas, actual + 1))
                    }
                  >
                    Siguiente
                    <FlechaDerecha aria-hidden="true" />
                  </Boton>
                </div>
              </div>
            )}
          </>
        )}
      </Tarjeta>
    </div>
  )
}
