# Manual de Uso: Gestión de Carreras y Preguntas en Mi Ruta

Este manual guía a los administradores del sistema **Mi Ruta** en el proceso completo para registrar una nueva carrera profesional en la base de conocimiento y crear preguntas con sus respectivas opciones de respuesta para el motor de inferencia.

---

## 📋 Prerrequisitos

1. Tener una cuenta con rol de **Administrador**.
2. Estar dentro de la sección **Administración** (`/administracion`).

---

## 🎓 Paso 1: Crear una Nueva Carrera

Antes de agregar preguntas o respuestas vinculadas a una carrera, la carrera debe existir y estar **activa** en la plataforma.

### Instrucciones paso a paso:

1. En el panel de **Administración de Mi Ruta**, haz clic en la pestaña **Carreras**.
2. Haz clic en el botón superior derecho **`+ Agregar carrera`**.
3. En el formulario flotante, completa los siguientes campos:
   - **Nombre:** Nombre oficial de la carrera (ej. *Ingeniería en Sistemas*, *Diseño Gráfico*, *Licenciatura en Psicología*).
   - **Descripción:** Breve resumen explicativo sobre la carrera, su enfoque y su campo laboral.
   - **Color:** Elige un color identificador (en formato hexadecimal o mediante el selector visual) que representará a la carrera en las gráficas de resultados.
   - **Habilidades (una por línea):** Escribe las habilidades que desarrolla o requiere la carrera, presionando `Enter` entre cada una.
     *Ejemplo:*
     ```text
     Pensamiento lógico y analítico
     Resolución de problemas
     Programación y desarrollo de software
     ```
   - **Próximos pasos (uno por línea):** Recomendaciones para el estudiante que obtenga afinidad con esta carrera.
     *Ejemplo:*
     ```text
     Aprender fundamentos de lógica de programación en Python
     Explorar cursos de estructuras de datos
     Participar en comunidades de código abierto
     ```
4. Haz clic en **`Guardar`**.
5. Verifica en el listado que la tarjeta de la carrera muestre la etiqueta **`Activa`**.

---

## ❓ Paso 2: Crear una Nueva Pregunta

Una vez registrada la carrera, puedes agregar preguntas al cuestionario vocacional y asociar respuestas específicas para cada carrera.

### Instrucciones paso a paso:

1. Dentro del panel de administración, selecciona la pestaña **Preguntas**.
2. Haz clic en el botón **`+ Agregar pregunta`**.
3. Completa los datos generales de la pregunta:
   - **Pregunta:** Redacta el enunciado principal que leerá el usuario.
     *Ejemplo:* `¿Qué tipo de proyectos te motivan a trabajar en tu tiempo libre?`
   - **Categoría:** Selecciona el área a la que pertenece la pregunta:
     - `Intereses`
     - `Habilidades`
     - `Materias favoritas`
4. **Configurar Opciones por Carrera:**
   - El sistema desplegará automáticamente una tarjeta por cada **carrera activa**.
   - Para cada carrera (incluyendo la nueva carrera que creaste), completa:
     - **Texto de la respuesta:** La opción que el usuario elegirá si se identifica con esa carrera.
     - **Motivo de afinidad:** La explicación pedagógica de por qué elegir esa opción demuestra compatibilidad con la carrera.
     - **Puntos:** Valor numérico de ponderación (por defecto es `3`).
5. **Requisito mínimo:** Debes completar al menos **dos opciones** válidas (con texto y motivo) asociadas a carreras activas.
6. Haz clic en **`Guardar pregunta`**.

---

## ⚙️ Paso 3: Configurar el Orden del Cuestionario (Opcional)

Puedes ajustar cómo se presentan las preguntas y respuestas a los estudiantes:

1. Ve a la pestaña **Configuración**.
2. **Preguntas:** Selecciona entre:
   - `Orden configurado`: Presenta las preguntas siempre en la secuencia definida por el administrador.
   - `Orden aleatorio`: Mezcla el orden de las preguntas para cada intento.
3. **Opciones de respuesta:** Selecciona entre:
   - `Orden configurado`: Conserva las opciones en el mismo orden.
   - `Orden aleatorio`: Desordena las opciones dentro de cada pregunta.

---

## 💡 Recomendaciones y Buenas Prácticas

- **Edición y Desactivación:** Si una carrera deja de impartirse o una pregunta entra en revisión, utiliza el botón **`Desactivar`** en lugar de eliminarla. Esto preservará el historial de evaluaciones de los usuarios.
- **Motivos de Afinidad Claros:** Los motivos de afinidad que redactes en cada opción son mostrados en los informes de resultados del estudiante para justificar la recomendación de la carrera. Redáctalos de forma clara y constructiva.
- **Mantener Equidad de Opciones:** Procura que cada pregunta tenga opciones de respuesta equilibradas para todas las carreras activas del sistema.
