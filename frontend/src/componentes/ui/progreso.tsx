import * as React from "react"
import * as PrimitivoProgreso from "@radix-ui/react-progress"

import { clases } from "@/lib/utilidades"

const Progreso = React.forwardRef<
  React.ElementRef<typeof PrimitivoProgreso.Root>,
  React.ComponentPropsWithoutRef<typeof PrimitivoProgreso.Root>
>(({ className, value, ...propiedades }, referencia) => (
  <PrimitivoProgreso.Root
    ref={referencia}
    className={clases("relative h-2.5 w-full overflow-hidden rounded-full bg-secondary", className)}
    {...propiedades}
  >
    <PrimitivoProgreso.Indicator
      className="h-full w-full flex-1 rounded-full bg-primary transition-transform duration-300"
      style={{ transform: `translateX(-${100 - (value || 0)}%)` }}
    />
  </PrimitivoProgreso.Root>
))
Progreso.displayName = PrimitivoProgreso.Root.displayName

export { Progreso }
