const CLAVE_TOKEN_ACCESO = "mi-ruta:token-acceso"

export function obtenerTokenAcceso() {
  return window.localStorage.getItem(CLAVE_TOKEN_ACCESO)
}

export function guardarTokenAcceso(tokenAcceso: string) {
  window.localStorage.setItem(CLAVE_TOKEN_ACCESO, tokenAcceso)
}

export function retirarTokenAcceso() {
  window.localStorage.removeItem(CLAVE_TOKEN_ACCESO)
}
