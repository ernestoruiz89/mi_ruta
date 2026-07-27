import * as React from "react"

import { clases } from "@/lib/utilidades"

const Tabla = React.forwardRef<HTMLTableElement, React.HTMLAttributes<HTMLTableElement>>(
  ({ className, ...propiedades }, referencia) => (
    <div className="relative w-full overflow-x-auto">
      <table
        ref={referencia}
        className={clases("w-full caption-bottom text-sm", className)}
        {...propiedades}
      />
    </div>
  ),
)
Tabla.displayName = "Tabla"

const EncabezadoTabla = React.forwardRef<
  HTMLTableSectionElement,
  React.HTMLAttributes<HTMLTableSectionElement>
>(({ className, ...propiedades }, referencia) => (
  <thead ref={referencia} className={clases("[&_tr]:border-b", className)} {...propiedades} />
))
EncabezadoTabla.displayName = "EncabezadoTabla"

const CuerpoTabla = React.forwardRef<
  HTMLTableSectionElement,
  React.HTMLAttributes<HTMLTableSectionElement>
>(({ className, ...propiedades }, referencia) => (
  <tbody
    ref={referencia}
    className={clases("[&_tr:last-child]:border-0", className)}
    {...propiedades}
  />
))
CuerpoTabla.displayName = "CuerpoTabla"

const FilaTabla = React.forwardRef<HTMLTableRowElement, React.HTMLAttributes<HTMLTableRowElement>>(
  ({ className, ...propiedades }, referencia) => (
    <tr
      ref={referencia}
      className={clases("border-b transition-colors hover:bg-muted/45", className)}
      {...propiedades}
    />
  ),
)
FilaTabla.displayName = "FilaTabla"

const CabeceraTabla = React.forwardRef<
  HTMLTableCellElement,
  React.ThHTMLAttributes<HTMLTableCellElement>
>(({ className, ...propiedades }, referencia) => (
  <th
    ref={referencia}
    className={clases(
      "h-11 px-4 text-left align-middle text-xs font-semibold uppercase tracking-wide text-muted-foreground",
      className,
    )}
    {...propiedades}
  />
))
CabeceraTabla.displayName = "CabeceraTabla"

const CeldaTabla = React.forwardRef<
  HTMLTableCellElement,
  React.TdHTMLAttributes<HTMLTableCellElement>
>(({ className, ...propiedades }, referencia) => (
  <td ref={referencia} className={clases("p-4 align-middle", className)} {...propiedades} />
))
CeldaTabla.displayName = "CeldaTabla"

export { CabeceraTabla, CeldaTabla, CuerpoTabla, EncabezadoTabla, FilaTabla, Tabla }
