import * as React from "react"

import { clases } from "@/lib/utilidades"

const Etiqueta = React.forwardRef<HTMLLabelElement, React.ComponentProps<"label">>(
  ({ className, ...propiedades }, referencia) => (
    <label
      ref={referencia}
      className={clases(
        "text-sm font-medium leading-none text-foreground peer-disabled:cursor-not-allowed peer-disabled:opacity-70",
        className,
      )}
      {...propiedades}
    />
  ),
)
Etiqueta.displayName = "Etiqueta"

export { Etiqueta }
