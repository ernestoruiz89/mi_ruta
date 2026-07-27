import * as React from "react"
import {
  cva as crearVariantes,
  type VariantProps as PropiedadesVariantes,
} from "class-variance-authority"

import { clases } from "@/lib/utilidades"

const variantesInsignia = crearVariantes(
  "inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-xs font-semibold leading-5 transition-colors focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2",
  {
    variants: {
      variante: {
        predeterminada: "border-transparent bg-primary text-primary-foreground",
        secundaria: "border-transparent bg-secondary text-secondary-foreground",
        contorno: "border-border bg-card text-foreground",
        aviso: "border-transparent bg-warning text-warning-foreground",
      },
    },
    defaultVariants: { variante: "predeterminada" },
  },
)

export type PropiedadesInsignia = React.HTMLAttributes<HTMLDivElement> &
  PropiedadesVariantes<typeof variantesInsignia>

function Insignia({ className, variante, ...propiedades }: PropiedadesInsignia) {
  return <div className={clases(variantesInsignia({ variante }), className)} {...propiedades} />
}

export { Insignia, variantesInsignia }
