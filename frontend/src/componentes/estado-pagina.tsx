import type { ReactNode } from "react"
import {
  AlertCircle as CirculoAlerta,
  Inbox as Bandeja,
  RefreshCw as Recargar,
} from "lucide-react"

import { Alerta, DescripcionAlerta, TituloAlerta } from "@/componentes/ui/alerta"
import { Boton } from "@/componentes/ui/boton"
import { ContenidoTarjeta, Tarjeta } from "@/componentes/ui/tarjeta"
import { Esqueleto } from "@/componentes/ui/esqueleto"

export function CargandoPagina({ etiqueta = "Cargando información…" }: { etiqueta?: string }) {
  return (
    <div className="rejilla-contenido" aria-busy="true" aria-live="polite">
      <span className="sr-only">{etiqueta}</span>
      <Tarjeta className="mx-auto max-w-3xl">
        <ContenidoTarjeta className="space-y-5 p-6 sm:p-8">
          <Esqueleto className="h-5 w-32" />
          <Esqueleto className="h-10 w-4/5" />
          <Esqueleto className="h-4 w-full" />
          <Esqueleto className="h-4 w-3/4" />
          <div className="grid gap-3 pt-2">
            <Esqueleto className="h-14 w-full" />
            <Esqueleto className="h-14 w-full" />
            <Esqueleto className="h-14 w-full" />
          </div>
        </ContenidoTarjeta>
      </Tarjeta>
    </div>
  )
}

export function EstadoError({
  titulo = "No pudimos cargar la información",
  mensaje,
  alReintentar,
}: {
  titulo?: string
  mensaje: string
  alReintentar?: () => void
}) {
  return (
    <div className="rejilla-contenido">
      <Alerta variante="destructiva" className="mx-auto max-w-3xl">
        <CirculoAlerta aria-hidden="true" />
        <div>
          <TituloAlerta>{titulo}</TituloAlerta>
          <DescripcionAlerta>
            <p>{mensaje}</p>
            {alReintentar && (
              <Boton
                type="button"
                variante="contorno"
                tamano="pequeno"
                className="mt-4"
                onClick={alReintentar}
              >
                <Recargar aria-hidden="true" />
                Intentar nuevamente
              </Boton>
            )}
          </DescripcionAlerta>
        </div>
      </Alerta>
    </div>
  )
}

export function EstadoVacio({
  titulo,
  descripcion,
  accion,
}: {
  titulo: string
  descripcion: string
  accion?: ReactNode
}) {
  return (
    <Tarjeta className="border-dashed">
      <ContenidoTarjeta className="flex flex-col items-center px-6 py-12 text-center">
        <span className="mb-4 flex size-12 items-center justify-center rounded-full bg-secondary text-primary">
          <Bandeja className="size-6" aria-hidden="true" />
        </span>
        <h3 className="text-lg font-semibold">{titulo}</h3>
        <p className="mt-2 max-w-md text-sm leading-relaxed text-muted-foreground">{descripcion}</p>
        {accion && <div className="mt-5">{accion}</div>}
      </ContenidoTarjeta>
    </Tarjeta>
  )
}
