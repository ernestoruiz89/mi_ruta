import * as React from "react"
import { Slot as Ranura } from "@radix-ui/react-slot"
import {
  cva as crearVariantes,
  type VariantProps as PropiedadesVariantes,
} from "class-variance-authority"

import { clases } from "@/lib/utilidades"

const variantesBoton = crearVariantes(
  "inline-flex min-h-10 items-center justify-center gap-2 whitespace-nowrap rounded-md text-sm font-semibold transition-colors outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-background disabled:pointer-events-none disabled:opacity-50 [&_svg]:pointer-events-none [&_svg]:size-4 [&_svg]:shrink-0",
  {
    variants: {
      variante: {
        predeterminada: "bg-primary text-primary-foreground shadow-sm hover:bg-primary/90",
        destructiva:
          "bg-destructive text-destructive-foreground shadow-sm hover:bg-destructive/90",
        contorno:
          "border border-input bg-card text-foreground shadow-sm hover:bg-accent hover:text-accent-foreground",
        secundaria:
          "bg-secondary text-secondary-foreground shadow-sm hover:bg-secondary/80",
        fantasma: "text-foreground hover:bg-accent hover:text-accent-foreground",
        enlace: "min-h-0 text-primary underline-offset-4 hover:underline",
      },
      tamano: {
        predeterminado: "h-10 px-4 py-2",
        pequeno: "h-9 min-h-9 rounded-md px-3",
        grande: "h-11 px-6",
        icono: "size-10 min-h-10",
      },
    },
    defaultVariants: {
      variante: "predeterminada",
      tamano: "predeterminado",
    },
  },
)

export interface PropiedadesBoton
  extends React.ButtonHTMLAttributes<HTMLButtonElement>,
    PropiedadesVariantes<typeof variantesBoton> {
  comoHijo?: boolean
}

const Boton = React.forwardRef<HTMLButtonElement, PropiedadesBoton>(
  ({ className, variante, tamano, comoHijo = false, ...propiedades }, referencia) => {
    const Componente = comoHijo ? Ranura : "button"
    return (
      <Componente
        className={clases(variantesBoton({ variante, tamano, className }))}
        ref={referencia}
        {...propiedades}
      />
    )
  },
)
Boton.displayName = "Boton"

export { Boton, variantesBoton }
