import { describe as describir, expect as esperar, it as prueba } from "vitest"

import {
  colorCarreraSeguro,
  formatearAfinidad,
  formatearFecha,
} from "@/lib/utilidades"

describir("utilidades de presentación", () => {
  prueba("limita la afinidad al rango de cero a cien", () => {
    esperar(formatearAfinidad(-15)).toBe("0%")
    esperar(formatearAfinidad(45.6)).toBe("46%")
    esperar(formatearAfinidad(130)).toBe("100%")
    esperar(formatearAfinidad(Number.NaN)).toBe("0%")
  })

  prueba("acepta colores hexadecimales y usa un color seguro en los demás casos", () => {
    esperar(colorCarreraSeguro("#A1b2C3")).toBe("#A1b2C3")
    esperar(colorCarreraSeguro("rojo")).toBe("#0f766e")
    esperar(colorCarreraSeguro(undefined)).toBe("#0f766e")
  })

  prueba("maneja fechas ausentes e inválidas sin fallar", () => {
    esperar(formatearFecha(null)).toBe("Sin fecha")
    esperar(formatearFecha("fecha-invalida")).toBe("fecha-invalida")
  })
})
