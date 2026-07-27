import * as React from "react"
import * as PrimitivoGrupoRadio from "@radix-ui/react-radio-group"
import { Circle as Circulo } from "lucide-react"

import { clases } from "@/lib/utilidades"

const GrupoRadio = React.forwardRef<
  React.ElementRef<typeof PrimitivoGrupoRadio.Root>,
  React.ComponentPropsWithoutRef<typeof PrimitivoGrupoRadio.Root>
>(({ className, ...propiedades }, referencia) => (
  <PrimitivoGrupoRadio.Root
    className={clases("grid gap-3", className)}
    {...propiedades}
    ref={referencia}
  />
))
GrupoRadio.displayName = PrimitivoGrupoRadio.Root.displayName

const OpcionRadio = React.forwardRef<
  React.ElementRef<typeof PrimitivoGrupoRadio.Item>,
  React.ComponentPropsWithoutRef<typeof PrimitivoGrupoRadio.Item>
>(({ className, ...propiedades }, referencia) => (
  <PrimitivoGrupoRadio.Item
    ref={referencia}
    className={clases(
      "aspect-square size-5 shrink-0 rounded-full border-2 border-input bg-card text-primary outline-none transition-colors focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50 data-[state=checked]:border-primary",
      className,
    )}
    {...propiedades}
  >
    <PrimitivoGrupoRadio.Indicator className="flex items-center justify-center">
      <Circulo className="size-2.5 fill-current" />
    </PrimitivoGrupoRadio.Indicator>
  </PrimitivoGrupoRadio.Item>
))
OpcionRadio.displayName = PrimitivoGrupoRadio.Item.displayName

export { GrupoRadio, OpcionRadio }
