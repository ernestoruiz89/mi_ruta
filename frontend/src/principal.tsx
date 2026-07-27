import { StrictMode } from "react"
import { createRoot } from "react-dom/client"
import { BrowserRouter } from "react-router-dom"

import { Aplicacion } from "@/aplicacion"
import { ProveedorAutenticacion } from "@/contexto/contexto-autenticacion"
import { ProveedorEvaluacion } from "@/contexto/contexto-evaluacion"
import "@/index.css"

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <BrowserRouter>
      <ProveedorAutenticacion>
        <ProveedorEvaluacion>
          <Aplicacion />
        </ProveedorEvaluacion>
      </ProveedorAutenticacion>
    </BrowserRouter>
  </StrictMode>,
)
