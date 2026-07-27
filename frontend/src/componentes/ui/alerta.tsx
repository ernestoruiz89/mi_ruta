import * as React from "react"
import {
  cva as crearVariantes,
  type VariantProps as PropiedadesVariantes,
} from "class-variance-authority"

import { clases } from "@/lib/utilidades"

const variantesAlerta = crearVariantes(
  "relative w-full rounded-lg border p-4 text-sm leading-relaxed [&>svg]:absolute [&>svg]:left-4 [&>svg]:top-4 [&>svg]:size-4 [&>svg+div]:pl-7",
  {
    variants: {
      variante: {
        predeterminada: "bg-card text-card-foreground",
        destructiva:
          "border-destructive/35 bg-destructive/5 text-destructive [&>svg]:text-destructive",
        informativa:
          "border-primary/25 bg-secondary/65 text-secondary-foreground [&>svg]:text-primary",
        aviso:
          "border-warning-foreground/15 bg-warning/55 text-warning-foreground [&>svg]:text-warning-foreground",
      },
    },
    defaultVariants: { variante: "predeterminada" },
  },
)

const Alerta = React.forwardRef<
  HTMLDivElement,
  React.HTMLAttributes<HTMLDivElement> & PropiedadesVariantes<typeof variantesAlerta>
>(({ className, variante, ...propiedades }, referencia) => (
  <div
    ref={referencia}
    role="alert"
    className={clases(variantesAlerta({ variante }), className)}
    {...propiedades}
  />
))
Alerta.displayName = "Alerta"

const TituloAlerta = React.forwardRef<
  HTMLHeadingElement,
  React.HTMLAttributes<HTMLHeadingElement>
>(({ className, ...propiedades }, referencia) => (
  <h5
    ref={referencia}
    className={clases("mb-1 font-semibold leading-none tracking-tight", className)}
    {...propiedades}
  />
))
TituloAlerta.displayName = "TituloAlerta"

const DescripcionAlerta = React.forwardRef<
  HTMLDivElement,
  React.HTMLAttributes<HTMLDivElement>
>(({ className, ...propiedades }, referencia) => (
  <div
    ref={referencia}
    className={clases("text-sm [&_p]:leading-relaxed", className)}
    {...propiedades}
  />
))
DescripcionAlerta.displayName = "DescripcionAlerta"

export { Alerta, DescripcionAlerta, TituloAlerta }
