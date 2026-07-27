import * as React from "react"
import * as DialogoPrimitivo from "@radix-ui/react-dialog"
import { X as CerrarIcono } from "lucide-react"

import { clases } from "@/lib/utilidades"

const Dialogo = DialogoPrimitivo.Root
const ActivadorDialogo = DialogoPrimitivo.Trigger
const CerrarDialogo = DialogoPrimitivo.Close

const ContenidoDialogo = React.forwardRef<
  React.ElementRef<typeof DialogoPrimitivo.Content>,
  React.ComponentPropsWithoutRef<typeof DialogoPrimitivo.Content>
>(({ className, children, ...propiedades }, referencia) => (
  <DialogoPrimitivo.Portal>
    <DialogoPrimitivo.Overlay className="fixed inset-0 z-50 bg-slate-950/55 backdrop-blur-[2px]" />
    <DialogoPrimitivo.Content
      ref={referencia}
      className={clases(
        "fixed left-1/2 top-1/2 z-50 max-h-[90vh] w-[calc(100%-2rem)] max-w-2xl -translate-x-1/2 -translate-y-1/2 overflow-y-auto rounded-xl border bg-card p-6 text-card-foreground shadow-2xl outline-none",
        className,
      )}
      {...propiedades}
    >
      {children}
      <DialogoPrimitivo.Close className="absolute right-4 top-4 rounded-md p-2 text-muted-foreground outline-none transition-colors hover:bg-accent hover:text-foreground focus-visible:ring-2 focus-visible:ring-ring">
        <CerrarIcono className="size-4" aria-hidden="true" />
        <span className="sr-only">Cerrar</span>
      </DialogoPrimitivo.Close>
    </DialogoPrimitivo.Content>
  </DialogoPrimitivo.Portal>
))
ContenidoDialogo.displayName = "ContenidoDialogo"

function EncabezadoDialogo({ className, ...propiedades }: React.HTMLAttributes<HTMLDivElement>) {
  return <div className={clases("mb-5 space-y-2 pr-9", className)} {...propiedades} />
}

const TituloDialogo = React.forwardRef<
  React.ElementRef<typeof DialogoPrimitivo.Title>,
  React.ComponentPropsWithoutRef<typeof DialogoPrimitivo.Title>
>(({ className, ...propiedades }, referencia) => (
  <DialogoPrimitivo.Title
    ref={referencia}
    className={clases("text-xl font-semibold tracking-tight", className)}
    {...propiedades}
  />
))
TituloDialogo.displayName = "TituloDialogo"

const DescripcionDialogo = React.forwardRef<
  React.ElementRef<typeof DialogoPrimitivo.Description>,
  React.ComponentPropsWithoutRef<typeof DialogoPrimitivo.Description>
>(({ className, ...propiedades }, referencia) => (
  <DialogoPrimitivo.Description
    ref={referencia}
    className={clases("text-sm leading-relaxed text-muted-foreground", className)}
    {...propiedades}
  />
))
DescripcionDialogo.displayName = "DescripcionDialogo"

export {
  ActivadorDialogo,
  CerrarDialogo,
  ContenidoDialogo,
  DescripcionDialogo,
  Dialogo,
  EncabezadoDialogo,
  TituloDialogo,
}
