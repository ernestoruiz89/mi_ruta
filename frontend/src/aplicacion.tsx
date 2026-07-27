import { Navigate, Route, Routes } from "react-router-dom"

import { MarcoAplicacion } from "@/componentes/marco-aplicacion"
import { RutaAdministrador, RutaProtegida } from "@/componentes/ruta-protegida"
import { PaginaAdministracion } from "@/paginas/pagina-administracion"
import { PaginaEvaluacion } from "@/paginas/pagina-evaluacion"
import { PaginaHistorial } from "@/paginas/pagina-historial"
import { PaginaInicio } from "@/paginas/pagina-inicio"
import { PaginaIniciarSesion } from "@/paginas/pagina-iniciar-sesion"
import { PaginaPerfil } from "@/paginas/pagina-perfil"
import { PaginaRegistro } from "@/paginas/pagina-registro"
import { PaginaResultado } from "@/paginas/pagina-resultado"

export function Aplicacion() {
  return (
    <MarcoAplicacion>
      <Routes>
        <Route path="/" element={<PaginaInicio />} />
        <Route path="/iniciar-sesion" element={<PaginaIniciarSesion />} />
        <Route path="/registro" element={<PaginaRegistro />} />
        <Route path="/test" element={<RutaProtegida><PaginaPerfil /></RutaProtegida>} />
        <Route path="/evaluacion" element={<RutaProtegida><PaginaEvaluacion /></RutaProtegida>} />
        <Route path="/resultado/:codigo" element={<RutaProtegida><PaginaResultado /></RutaProtegida>} />
        <Route path="/historial" element={<PaginaHistorial />} />
        <Route path="/administracion" element={<RutaAdministrador><PaginaAdministracion /></RutaAdministrador>} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </MarcoAplicacion>
  )
}
