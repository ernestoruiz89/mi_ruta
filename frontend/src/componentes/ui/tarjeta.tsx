import * as React from "react"

import { clases } from "@/lib/utilidades"

const Tarjeta = React.forwardRef<HTMLDivElement, React.HTMLAttributes<HTMLDivElement>>(
  ({ className, ...propiedades }, referencia) => (
    <div
      ref={referencia}
      className={clases(
        "rounded-xl border bg-card text-card-foreground shadow-[0_12px_35px_-22px_rgba(15,23,42,0.35)]",
        className,
      )}
      {...propiedades}
    />
  ),
)
Tarjeta.displayName = "Tarjeta"

const EncabezadoTarjeta = React.forwardRef<HTMLDivElement, React.HTMLAttributes<HTMLDivElement>>(
  ({ className, ...propiedades }, referencia) => (
    <div
      ref={referencia}
      className={clases("flex flex-col space-y-2 p-6", className)}
      {...propiedades}
    />
  ),
)
EncabezadoTarjeta.displayName = "EncabezadoTarjeta"

const TituloTarjeta = React.forwardRef<
  HTMLHeadingElement,
  React.HTMLAttributes<HTMLHeadingElement>
>(({ className, ...propiedades }, referencia) => (
  <h2
    ref={referencia}
    className={clases("text-xl font-semibold tracking-tight", className)}
    {...propiedades}
  />
))
TituloTarjeta.displayName = "TituloTarjeta"

const DescripcionTarjeta = React.forwardRef<
  HTMLParagraphElement,
  React.HTMLAttributes<HTMLParagraphElement>
>(({ className, ...propiedades }, referencia) => (
  <p
    ref={referencia}
    className={clases("text-sm leading-relaxed text-muted-foreground", className)}
    {...propiedades}
  />
))
DescripcionTarjeta.displayName = "DescripcionTarjeta"

const ContenidoTarjeta = React.forwardRef<HTMLDivElement, React.HTMLAttributes<HTMLDivElement>>(
  ({ className, ...propiedades }, referencia) => (
    <div ref={referencia} className={clases("p-6 pt-0", className)} {...propiedades} />
  ),
)
ContenidoTarjeta.displayName = "ContenidoTarjeta"

const PieTarjeta = React.forwardRef<HTMLDivElement, React.HTMLAttributes<HTMLDivElement>>(
  ({ className, ...propiedades }, referencia) => (
    <div
      ref={referencia}
      className={clases("flex items-center p-6 pt-0", className)}
      {...propiedades}
    />
  ),
)
PieTarjeta.displayName = "PieTarjeta"

export {
  ContenidoTarjeta,
  DescripcionTarjeta,
  EncabezadoTarjeta,
  PieTarjeta,
  Tarjeta,
  TituloTarjeta,
}
