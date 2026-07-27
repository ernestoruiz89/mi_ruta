import ruta from "node:path"
import estilosTailwind from "@tailwindcss/vite"
import complementoReact from "@vitejs/plugin-react"
import { defineConfig as definirConfiguracion } from "vite"

export default definirConfiguracion({
  plugins: [complementoReact(), estilosTailwind()],
  server: {
    allowedHosts: ["powerful-volt-beef-viewpicture.trycloudflare.com"],
    proxy: {
      "/api": {
        target: "http://127.0.0.1:5000",
        changeOrigin: true,
      },
    },
  },
  resolve: {
    alias: {
      "@": ruta.resolve(__dirname, "./src"),
    },
  },
})
