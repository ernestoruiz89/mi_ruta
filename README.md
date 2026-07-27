# Mi Ruta

Sistema experto web de orientación académica. Usa React para la interfaz y dos backends Flask independientes: una base de conocimiento configurable y un motor de inferencia que autentica, evalúa, guarda resultados y genera certificados PDF.

## Arquitectura

```text
React :5173
   |
   v
Motor de inferencia Flask :5000
   |-- inferencia.db (usuarios, evaluaciones, historial y evidencias)
   |
   +-- HTTP interno + X-Clave-Servicio --> Base de conocimiento Flask :5001
                                         +-- conocimiento.db (carreras, preguntas y reglas)
```

El navegador solo consume `http://localhost:5000/api`. El motor verifica sesiones y permisos administrativos antes de reenviar cambios al servicio de conocimiento. La base de conocimiento escucha únicamente en `127.0.0.1` y no habilita CORS público.

## Estructura

```text
backend/
├── motor_inferencia/       autenticación, inferencia, historial, estadísticas y PDF
├── base_conocimiento/      carreras, preguntas, opciones, reglas y versiones
├── instance/mi_ruta.db     respaldo sin uso del backend monolítico anterior
├── .venv/                  entorno Python compartido
└── requirements.txt
frontend/                   React, TypeScript, Vite y componentes shadcn/ui
docs/                       análisis funcional y técnico
iniciar_app.bat             inicio de los tres procesos con doble clic
```

Las bases activas son `backend/motor_inferencia/instance/inferencia.db` y `backend/base_conocimiento/instance/conocimiento.db`. La antigua `backend/instance/mi_ruta.db` se conserva intacta como respaldo y no se consulta.

## Inicio en Windows

Ejecuta `iniciar_app.bat` con doble clic. El iniciador instala dependencias faltantes, aplica las migraciones, crea las semillas y abre:

- interfaz: `http://localhost:5173`;
- motor: `http://localhost:5000`;
- conocimiento: `http://localhost:5001`.

Para detener el sistema, cierra las tres ventanas de servicio.

La cuenta administrativa inicial es `administrador@miruta.local` con contraseña `Cambiar123!`. Cambia `CLAVE_SECRETA`, `CLAVE_SERVICIO` y `CONTRASENA_ADMINISTRADOR` en los archivos `.env` antes de usar la aplicación fuera de un entorno local. `CLAVE_SERVICIO` debe ser idéntica en ambos backends.

## Inicio manual

```powershell
py -3.12 -m venv backend\.venv
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
Copy-Item backend\base_conocimiento\.env.example backend\base_conocimiento\.env
Copy-Item backend\motor_inferencia\.env.example backend\motor_inferencia\.env

cd backend\base_conocimiento
..\.venv\Scripts\python.exe -m flask --app ejecutar:aplicacion run --port 5001

cd ..\motor_inferencia
..\.venv\Scripts\python.exe -m flask --app ejecutar:aplicacion run --port 5000

cd ..\..\frontend
pnpm install
pnpm dev
```

### Restablecer la contraseña del administrador

Si se pierde la contraseña de una cuenta administradora, ejecuta desde la raíz
del proyecto:

```powershell
Push-Location backend\motor_inferencia
..\.venv\Scripts\python.exe -m flask --app ejecutar:aplicacion restablecer-clave-admin
Pop-Location
```

El comando solicita el correo y pide la nueva contraseña dos veces sin mostrarla
en pantalla. También se puede indicar el correo agregando
`--correo administrador@miruta.local`.

## Responsabilidades

### Base de conocimiento

- Mantiene carreras, preguntas, opciones y reglas SI-ENTONCES.
- Conserva la configuración global del orden del cuestionario. El administrador puede mostrar las preguntas y sus opciones en el orden configurado o de forma aleatoria, de manera independiente.
- Genera una versión nueva cuando cambia la configuración.
- Expone solamente rutas internas protegidas por `X-Clave-Servicio`.
- No conoce usuarios, evaluaciones ni certificados.

### Motor de inferencia

- Registra usuarios y valida tokens y roles.
- Obtiene por HTTP la versión activa del conocimiento.
- Rechaza cuestionarios desactualizados con HTTP 409.
- Ejecuta reglas deterministas y guarda instantáneas; los resultados históricos no cambian al editar conocimiento.
- Mantiene historial público anónimo, historial privado, estadísticas y certificados.
- Si conocimiento está caído responde 503 solo en cuestionario, evaluación y administración de reglas; autenticación e historial continúan disponibles.

## API

Los contratos públicos permanecen en el motor (`:5000`): autenticación, `/api/cuestionario`, evaluaciones, historial, estadísticas y administración. Las respuestas exitosas usan `{ "datos": ... }` y los errores `{ "error": { "codigo": "...", "mensaje": "..." } }`.

La base (`:5001`) ofrece `/api/salud` y las rutas protegidas:

- `GET /api/interno/cuestionario`;
- `GET /api/interno/conocimiento`;
- `GET` y `PUT /api/interno/configuracion`;
- CRUD de `/api/interno/carreras`;
- CRUD de `/api/interno/preguntas`.

## Orden del cuestionario

En **Administración > Configuración**, un administrador puede seleccionar por separado:

- preguntas en orden configurado o aleatorio;
- opciones de respuesta en orden configurado o aleatorio.

El valor inicial es **Orden configurado** para ambos controles. La aleatorización solo reordena los elementos existentes: cada pregunta y cada opción aparece exactamente una vez, sin repeticiones. No cambia las reglas, los puntajes ni la versión del conocimiento.

## Pruebas

```powershell
$env:PYTHONPATH='backend/base_conocimiento'
backend\.venv\Scripts\python.exe -m pytest backend\base_conocimiento\tests -q

$env:PYTHONPATH='backend/motor_inferencia'
backend\.venv\Scripts\python.exe -m pytest backend\motor_inferencia\tests -q

pnpm --dir frontend test -- --run
pnpm --dir frontend build
```

El resultado es orientativo: no mide capacidad, no garantiza éxito académico y no sustituye el acompañamiento profesional.
