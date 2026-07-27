import { useEffect, useMemo, useRef, useState } from "react"
import {
  ArrowLeft as FlechaIzquierda,
  ArrowRight as FlechaDerecha,
  CheckCircle2 as CirculoVerificado,
  ClipboardList as ListaPortapapeles,
  LoaderCircle as CirculoCarga,
  UserRound as Usuario,
} from "lucide-react"
import { Link, useNavigate } from "react-router-dom"

import { CargandoPagina, EstadoError, EstadoVacio } from "@/componentes/estado-pagina"
import { Alerta, DescripcionAlerta, TituloAlerta } from "@/componentes/ui/alerta"
import { Boton } from "@/componentes/ui/boton"
import { GrupoRadio, OpcionRadio } from "@/componentes/ui/grupo-radio"
import { Insignia } from "@/componentes/ui/insignia"
import { Progreso } from "@/componentes/ui/progreso"
import {
  ContenidoTarjeta,
  DescripcionTarjeta,
  EncabezadoTarjeta,
  PieTarjeta,
  Tarjeta,
  TituloTarjeta,
} from "@/componentes/ui/tarjeta"
import { usarEvaluacion } from "@/contexto/contexto-evaluacion"
import { api, obtenerMensajeError } from "@/lib/api"
import { clases } from "@/lib/utilidades"
import { crearCargaEvaluacion } from "@/lib/validacion"
import type { Cuestionario, PreguntaCuestionario } from "@/tipos/api"

const nombresCategorias: Record<string, string> = {
  intereses: "Intereses",
  habilidades: "Habilidades",
  materias: "Materias favoritas",
}

function ordenarPreguntas(preguntas: PreguntaCuestionario[]) {
  return [...preguntas]
    .sort((primera, segunda) => primera.orden - segunda.orden)
    .map((pregunta) => ({
      ...pregunta,
      opciones: [...pregunta.opciones].sort((primera, segunda) => primera.orden - segunda.orden),
    }))
}

export function PaginaEvaluacion() {
  const navegar = useNavigate()
  const tituloPregunta = useRef<HTMLHeadingElement>(null)
  const {
    estudiante,
    respuestas,
    pasoActual,
    definirRespuesta,
    definirPasoActual,
    definirUltimoResultado,
    sincronizarVersionCuestionario,
  } = usarEvaluacion()
  const [cuestionario, definirCuestionario] = useState<Cuestionario | null>(null)
  const [cargando, definirCargando] = useState(true)
  const [mensajeError, definirMensajeError] = useState<string | null>(null)
  const [errorRespuesta, definirErrorRespuesta] = useState<string | null>(null)
  const [enviando, definirEnviando] = useState(false)
  const [intentoCarga, definirIntentoCarga] = useState(0)

  useEffect(() => {
    const controlador = new AbortController()
    definirCargando(true)
    definirMensajeError(null)

    api
      .obtenerCuestionario(controlador.signal)
      .then((datos) => {
        sincronizarVersionCuestionario(datos.version)
        definirCuestionario({ ...datos, preguntas: ordenarPreguntas(datos.preguntas) })
      })
      .catch((error: unknown) => {
        if (error instanceof DOMException && error.name === "AbortError") return
        definirMensajeError(obtenerMensajeError(error))
      })
      .finally(() => {
        if (!controlador.signal.aborted) definirCargando(false)
      })

    return () => controlador.abort()
  }, [intentoCarga])

  const preguntas = cuestionario?.preguntas ?? []
  const indiceSeguro = preguntas.length > 0 ? Math.min(pasoActual, preguntas.length - 1) : 0
  const pregunta = preguntas[indiceSeguro]

  useEffect(() => {
    if (preguntas.length > 0 && pasoActual !== indiceSeguro) {
      definirPasoActual(indiceSeguro)
    }
  }, [definirPasoActual, indiceSeguro, pasoActual, preguntas.length])

  const categoriaVisible = useMemo(() => {
    if (!pregunta) return ""
    return (
      cuestionario?.categorias.find((categoria) => categoria.clave === pregunta.categoria)?.nombre ||
      nombresCategorias[pregunta.categoria] ||
      pregunta.categoria
    )
  }, [cuestionario?.categorias, pregunta])

  const respuestaActual = pregunta ? respuestas[String(pregunta.id)] : undefined
  const porcentaje = preguntas.length > 0 ? ((indiceSeguro + 1) / preguntas.length) * 100 : 0
  const cantidadRespondida = preguntas.filter(
    (elemento) => respuestas[String(elemento.id)] !== undefined,
  ).length

  const seleccionarOpcion = (valor: string) => {
    if (!pregunta) return
    const opcion = pregunta.opciones.find((elemento) => String(elemento.id) === valor)
    if (!opcion) return
    definirRespuesta(pregunta.id, opcion.id)
    definirErrorRespuesta(null)
  }

  const irAtras = () => {
    definirErrorRespuesta(null)
    if (indiceSeguro === 0) {
      navegar("/test")
      return
    }
    definirPasoActual(indiceSeguro - 1)
    window.scrollTo({ top: 0, behavior: "smooth" })
  }

  const continuar = async () => {
    if (!pregunta || !cuestionario || respuestaActual === undefined) {
      definirErrorRespuesta("Selecciona una opción antes de continuar.")
      return
    }

    if (indiceSeguro < preguntas.length - 1) {
      definirPasoActual(indiceSeguro + 1)
      definirErrorRespuesta(null)
      window.scrollTo({ top: 0, behavior: "smooth" })
      window.setTimeout(() => tituloPregunta.current?.focus(), 350)
      return
    }

    definirEnviando(true)
    definirErrorRespuesta(null)
    try {
      const carga = crearCargaEvaluacion(
        estudiante,
        preguntas,
        respuestas,
        cuestionario.version,
      )
      const resultado = await api.crearEvaluacion(carga)
      definirUltimoResultado(resultado)
      navegar(`/resultado/${encodeURIComponent(resultado.codigo)}`)
    } catch (error) {
      definirErrorRespuesta(obtenerMensajeError(error))
    } finally {
      definirEnviando(false)
    }
  }

  if (!estudiante.nombre_completo.trim()) {
    return (
      <div className="rejilla-contenido">
        <Tarjeta className="mx-auto max-w-xl">
          <EncabezadoTarjeta>
            <span className="mb-2 flex size-11 items-center justify-center rounded-full bg-secondary text-primary">
              <Usuario aria-hidden="true" />
            </span>
            <TituloTarjeta>Completa tu perfil primero</TituloTarjeta>
            <DescripcionTarjeta>
              Necesitamos tu nombre para guardar la consulta y preparar el certificado.
            </DescripcionTarjeta>
          </EncabezadoTarjeta>
          <ContenidoTarjeta>
            <Boton comoHijo>
              <Link to="/test">Ir al formulario de perfil</Link>
            </Boton>
          </ContenidoTarjeta>
        </Tarjeta>
      </div>
    )
  }

  if (cargando) return <CargandoPagina etiqueta="Cargando cuestionario…" />

  if (mensajeError) {
    return (
      <EstadoError
        mensaje={mensajeError}
        alReintentar={() => definirIntentoCarga((actual) => actual + 1)}
      />
    )
  }

  if (!pregunta) {
    return (
      <div className="rejilla-contenido">
        <EstadoVacio
          titulo="El cuestionario aún no está disponible"
          descripcion="No hay preguntas publicadas. Intenta nuevamente cuando el servicio tenga una versión activa."
          accion={
            <Boton variante="contorno" onClick={() => definirIntentoCarga((actual) => actual + 1)}>
              Volver a consultar
            </Boton>
          }
        />
      </div>
    )
  }

  return (
    <div className="rejilla-contenido">
      <div className="mx-auto max-w-3xl">
        <div className="mb-5 flex flex-wrap items-center justify-between gap-3 text-sm">
          <div className="flex items-center gap-2 text-muted-foreground">
            <ListaPortapapeles className="size-4 text-primary" aria-hidden="true" />
            <span>Evaluación de {estudiante.nombre_completo}</span>
          </div>
          <span className="font-medium text-muted-foreground">
            {cantidadRespondida} de {preguntas.length} respondidas
          </span>
        </div>

        <Tarjeta className="overflow-hidden">
          <div className="border-b bg-muted/35 px-6 py-5 sm:px-8">
            <div className="mb-3 flex items-center justify-between gap-4 text-xs font-medium">
              <span className="text-primary">
                Pregunta {indiceSeguro + 1} de {preguntas.length}
              </span>
              <span className="text-muted-foreground">{Math.round(porcentaje)}% completado</span>
            </div>
            <Progreso value={porcentaje} aria-label={`${Math.round(porcentaje)}% completado`} />
          </div>

          <EncabezadoTarjeta className="px-6 pb-4 pt-7 sm:px-8">
            <Insignia variante="secundaria" className="w-fit capitalize">
              {categoriaVisible}
            </Insignia>
            <TituloTarjeta
              ref={tituloPregunta}
              tabIndex={-1}
              className="texto-equilibrado pt-2 text-2xl leading-tight outline-none sm:text-3xl"
            >
              {pregunta.texto}
            </TituloTarjeta>
            <DescripcionTarjeta>Elige la opción que más se acerque a ti.</DescripcionTarjeta>
          </EncabezadoTarjeta>

          <ContenidoTarjeta className="px-6 sm:px-8">
            <GrupoRadio
              value={respuestaActual === undefined ? "" : String(respuestaActual)}
              onValueChange={seleccionarOpcion}
              aria-label={pregunta.texto}
            >
              {pregunta.opciones.map((opcion, indice) => {
                const estaSeleccionada = String(respuestaActual) === String(opcion.id)
                const idOpcion = `opcion-${indiceSeguro}-${indice}`

                return (
                  <label
                    key={opcion.id}
                    htmlFor={idOpcion}
                    className={clases(
                      "flex min-h-14 cursor-pointer items-start gap-3 rounded-lg border bg-card p-4 text-sm leading-relaxed transition-colors hover:border-primary/45 hover:bg-secondary/35",
                      estaSeleccionada && "border-primary bg-secondary/60 ring-1 ring-primary/15",
                    )}
                  >
                    <OpcionRadio id={idOpcion} value={String(opcion.id)} className="mt-0.5" />
                    <span className="font-medium">{opcion.texto}</span>
                    {estaSeleccionada && (
                      <CirculoVerificado
                        className="ml-auto mt-0.5 size-4 shrink-0 text-primary"
                        aria-hidden="true"
                      />
                    )}
                  </label>
                )
              })}
            </GrupoRadio>

            {errorRespuesta && (
              <Alerta variante="destructiva" className="mt-5" aria-live="assertive">
                <DescripcionAlerta>{errorRespuesta}</DescripcionAlerta>
              </Alerta>
            )}
          </ContenidoTarjeta>

          <PieTarjeta className="flex flex-col-reverse justify-between gap-3 border-t bg-muted/20 px-6 py-5 sm:flex-row sm:px-8">
            <Boton
              type="button"
              variante="contorno"
              onClick={irAtras}
              disabled={enviando}
              className="w-full sm:w-auto"
            >
              <FlechaIzquierda aria-hidden="true" />
              {indiceSeguro === 0 ? "Volver al perfil" : "Atrás"}
            </Boton>
            <Boton
              type="button"
              onClick={continuar}
              disabled={respuestaActual === undefined || enviando}
              className="w-full sm:w-auto"
            >
              {enviando ? (
                <>
                  <CirculoCarga className="animate-spin" aria-hidden="true" />
                  Analizando respuestas…
                </>
              ) : indiceSeguro === preguntas.length - 1 ? (
                <>
                  Ver mi resultado
                  <CirculoVerificado aria-hidden="true" />
                </>
              ) : (
                <>
                  Siguiente
                  <FlechaDerecha aria-hidden="true" />
                </>
              )}
            </Boton>
          </PieTarjeta>
        </Tarjeta>

        <p className="mt-4 text-center text-xs leading-relaxed text-muted-foreground">
          Tus respuestas se conservan en esta sesión para que puedas volver y revisarlas.
        </p>
      </div>
    </div>
  )
}
