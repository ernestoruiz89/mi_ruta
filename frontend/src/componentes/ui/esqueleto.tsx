import type { HTMLAttributes } from "react"

import { clases } from "@/lib/utilidades"

export function Esqueleto({ className, ...propiedades }: HTMLAttributes<HTMLDivElement>) {
  return <div className={clases("animate-pulse rounded-md bg-muted", className)} {...propiedades} />
}
