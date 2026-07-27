import { clsx, type ClassValue as ValorClase } from "clsx"
import { twMerge as combinarTailwind } from "tailwind-merge"

export function clases(...entradas: ValorClase[]) {
  return combinarTailwind(clsx(entradas))
}

export function formatearFecha(valor: string | null | undefined, incluirHora = false) {
  if (!valor) return "Sin fecha"

  const fecha = new Date(valor)
  if (Number.isNaN(fecha.getTime())) return valor

  return new Intl.DateTimeFormat("es-NI", {
    day: "2-digit",
    month: "short",
    year: "numeric",
    ...(incluirHora
      ? {
          hour: "2-digit" as const,
          minute: "2-digit" as const,
        }
      : {}),
  }).format(fecha)
}

export function formatearAfinidad(valor: number) {
  const valorSeguro = Number.isFinite(valor) ? valor : 0
  return `${Math.round(Math.min(100, Math.max(0, valorSeguro)))}%`
}

export function colorCarreraSeguro(valor: string | null | undefined) {
  if (!valor) return "#0f766e"
  return /^#[0-9a-f]{6}$/i.test(valor) ? valor : "#0f766e"
}
