import * as React from "react"

import { clases } from "@/lib/utilidades"

const Entrada = React.forwardRef<HTMLInputElement, React.ComponentProps<"input">>(
  ({ className, type, ...propiedades }, referencia) => (
    <input
      type={type}
      className={clases(
        "flex h-10 w-full rounded-md border border-input bg-card px-3 py-2 text-base text-foreground shadow-sm outline-none transition-colors placeholder:text-muted-foreground focus-visible:border-ring focus-visible:ring-2 focus-visible:ring-ring/25 disabled:cursor-not-allowed disabled:opacity-50 sm:text-sm",
        className,
      )}
      ref={referencia}
      {...propiedades}
    />
  ),
)
Entrada.displayName = "Entrada"

export { Entrada }
