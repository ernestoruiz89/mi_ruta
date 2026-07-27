import { type FormEvent, useEffect, useMemo, useState } from "react"
import {
  BookOpen as Libro,
  BriefcaseBusiness as Portafolio,
  History as Historial,
  KeyRound as Llave,
  Pencil as Editar,
  Plus as Suma,
  RefreshCw as Recargar,
  Save as Guardar,
  SlidersHorizontal as Configuracion,
  Users as Usuarios,
} from "lucide-react"
import { Link } from "react-router-dom"

import { CargandoPagina, EstadoError } from "@/componentes/estado-pagina"
import { Alerta, DescripcionAlerta } from "@/componentes/ui/alerta"
import { Boton } from "@/componentes/ui/boton"
import {
  CerrarDialogo,
  ContenidoDialogo,
  DescripcionDialogo,
  Dialogo,
  EncabezadoDialogo,
  TituloDialogo,
} from "@/componentes/ui/dialogo"
import { Entrada } from "@/componentes/ui/entrada"
import { Etiqueta } from "@/componentes/ui/etiqueta"
import { Insignia } from "@/componentes/ui/insignia"
import { ContenidoTarjeta, DescripcionTarjeta, EncabezadoTarjeta, Tarjeta, TituloTarjeta } from "@/componentes/ui/tarjeta"
import { CabeceraTabla, CeldaTabla, CuerpoTabla, EncabezadoTabla, FilaTabla, Tabla } from "@/componentes/ui/tabla"
import { api, obtenerMensajeError } from "@/lib/api"
import type {
  CarreraAdministracion,
  ConfiguracionCuestionario,
  OpcionAdministracion,
  PreguntaAdministracion,
  RolUsuario,
  Usuario,
} from "@/tipos/api"

type Seccion = "usuarios" | "carreras" | "preguntas" | "configuracion"

interface FormularioCarrera {
  id?: number
  nombre: string
  descripcion: string
  color: string
  habilidades: string
  proximosPasos: string
}

interface FormularioUsuario {
  nombreCompleto: string
  correo: string
  contrasena: string
  rol: RolUsuario
}

const usuarioVacio: FormularioUsuario = {
  nombreCompleto: "",
  correo: "",
  contrasena: "",
  rol: "usuario",
}

const carreraVacia: FormularioCarrera = {
  nombre: "",
  descripcion: "",
  color: "#2563EB",
  habilidades: "",
  proximosPasos: "",
}

export function PaginaAdministracion() {
  const [seccion, definirSeccion] = useState<Seccion>("usuarios")
  const [usuarios, definirUsuarios] = useState<Usuario[]>([])
  const [carreras, definirCarreras] = useState<CarreraAdministracion[]>([])
  const [preguntas, definirPreguntas] = useState<PreguntaAdministracion[]>([])
  const [configuracion, definirConfiguracion] = useState<ConfiguracionCuestionario | null>(null)
  const [cargando, definirCargando] = useState(true)
  const [procesando, definirProcesando] = useState(false)
  const [mensajeError, definirMensajeError] = useState<string | null>(null)
  const [mensajeExito, definirMensajeExito] = useState<string | null>(null)
  const [intento, definirIntento] = useState(0)
  const [formularioCarrera, definirFormularioCarrera] = useState<FormularioCarrera>(carreraVacia)
  const [formularioUsuario, definirFormularioUsuario] = useState<FormularioUsuario>(usuarioVacio)
  const [contrasenasUsuario, definirContrasenasUsuario] = useState<Record<number, string>>({})
  const [modalUsuarioAbierto, definirModalUsuarioAbierto] = useState(false)
  const [modalCarreraAbierto, definirModalCarreraAbierto] = useState(false)
  const [modalPreguntaAbierto, definirModalPreguntaAbierto] = useState(false)
  const [preguntaEditada, definirPreguntaEditada] = useState<PreguntaAdministracion | null>(null)
  const [textoPregunta, definirTextoPregunta] = useState("")
  const [categoriaPregunta, definirCategoriaPregunta] = useState("intereses")
  const [opcionesPregunta, definirOpcionesPregunta] = useState<OpcionAdministracion[]>([])

  const carrerasActivas = useMemo(() => carreras.filter((carrera) => carrera.activa), [carreras])

  const cargarDatos = async () => {
    definirCargando(true)
    definirMensajeError(null)
    try {
      const [usuariosRecibidos, carrerasRecibidas, preguntasRecibidas, configuracionRecibida] = await Promise.all([
        api.obtenerUsuarios(),
        api.obtenerCarrerasAdministracion(),
        api.obtenerPreguntasAdministracion(),
        api.obtenerConfiguracionCuestionario(),
      ])
      definirUsuarios(usuariosRecibidos)
      definirCarreras(carrerasRecibidas)
      definirPreguntas(preguntasRecibidas)
      definirConfiguracion(configuracionRecibida)
    } catch (error) {
      definirMensajeError(obtenerMensajeError(error))
    } finally {
      definirCargando(false)
    }
  }

  useEffect(() => {
    void cargarDatos()
  }, [intento])

  const ejecutar = async (accion: () => Promise<unknown>, mensaje: string) => {
    definirProcesando(true)
    definirMensajeError(null)
    definirMensajeExito(null)
    try {
      await accion()
      definirMensajeExito(mensaje)
      await cargarDatos()
      return true
    } catch (error) {
      definirMensajeError(obtenerMensajeError(error))
      return false
    } finally {
      definirProcesando(false)
    }
  }

  const cambiarUsuario = (usuario: Usuario, campo: "activo" | "rol", valor: boolean | RolUsuario) => {
    void ejecutar(
      () => api.actualizarUsuario(usuario.id, { [campo]: valor }),
      "Usuario actualizado correctamente.",
    )
  }

  const guardarUsuario = (evento: FormEvent<HTMLFormElement>) => {
    evento.preventDefault()
    void ejecutar(
      () => api.crearUsuario({
        nombre_completo: formularioUsuario.nombreCompleto,
        correo: formularioUsuario.correo,
        contrasena: formularioUsuario.contrasena,
        rol: formularioUsuario.rol,
      }),
      "Usuario creado correctamente.",
    ).then((exito) => {
      if (exito) {
        definirFormularioUsuario(usuarioVacio)
        definirModalUsuarioAbierto(false)
      }
    })
  }

  const cambiarContrasenaUsuario = (usuario: Usuario) => {
    const contrasena = contrasenasUsuario[usuario.id] ?? ""
    void ejecutar(
      () => api.actualizarUsuario(usuario.id, { contrasena }),
      `Contraseña de ${usuario.nombre_completo} actualizada.`,
    ).then((exito) => {
      if (!exito) return
      definirContrasenasUsuario((actuales) => {
        const siguientes = { ...actuales }
        delete siguientes[usuario.id]
        return siguientes
      })
    })
  }

  const editarCarrera = (carrera: CarreraAdministracion) => {
    definirFormularioCarrera({
      id: carrera.id,
      nombre: carrera.nombre,
      descripcion: carrera.descripcion_breve,
      color: carrera.color,
      habilidades: carrera.habilidades.join("\n"),
      proximosPasos: carrera.proximos_pasos.join("\n"),
    })
    definirModalCarreraAbierto(true)
  }

  const guardarCarrera = (evento: FormEvent<HTMLFormElement>) => {
    evento.preventDefault()
    const carga = {
      nombre: formularioCarrera.nombre,
      descripcion_breve: formularioCarrera.descripcion,
      color: formularioCarrera.color,
      habilidades: formularioCarrera.habilidades.split("\n").map((texto) => texto.trim()).filter(Boolean),
      proximos_pasos: formularioCarrera.proximosPasos.split("\n").map((texto) => texto.trim()).filter(Boolean),
    }
    const accion = formularioCarrera.id
      ? () => api.actualizarCarrera(formularioCarrera.id!, carga)
      : () => api.crearCarrera(carga)
    void ejecutar(accion, formularioCarrera.id ? "Carrera actualizada." : "Carrera agregada.").then((exito) => {
      if (exito) {
        definirFormularioCarrera(carreraVacia)
        definirModalCarreraAbierto(false)
      }
    })
  }

  const limpiarPregunta = () => {
    definirPreguntaEditada(null)
    definirTextoPregunta("")
    definirCategoriaPregunta("intereses")
    definirOpcionesPregunta([])
  }

  const prepararPregunta = (pregunta?: PreguntaAdministracion) => {
    definirPreguntaEditada(pregunta ?? null)
    definirTextoPregunta(pregunta?.texto ?? "")
    definirCategoriaPregunta(pregunta?.categoria ?? "intereses")
    definirOpcionesPregunta(
      carrerasActivas.map((carrera) => {
        const existente = pregunta?.opciones.find((opcion) => opcion.carrera_id === carrera.id)
        return existente ?? {
          texto: "",
          carrera_id: carrera.id,
          puntos: 3,
          razon: "",
        }
      }),
    )
    definirModalPreguntaAbierto(true)
  }

  const cambiarOpcion = (carreraId: number, campo: "texto" | "razon" | "puntos", valor: string) => {
    definirOpcionesPregunta((actuales) =>
      actuales.map((opcion) =>
        opcion.carrera_id === carreraId
          ? { ...opcion, [campo]: campo === "puntos" ? Number(valor) : valor }
          : opcion,
      ),
    )
  }

  const guardarPregunta = (evento: FormEvent<HTMLFormElement>) => {
    evento.preventDefault()
    const opciones = opcionesPregunta.filter((opcion) => opcion.texto.trim() && opcion.razon.trim())
    if (opciones.length < 2) {
      definirMensajeError("Completa al menos dos opciones asociadas a carreras activas.")
      return
    }
    const carga = { texto: textoPregunta, categoria: categoriaPregunta, opciones }
    const accion = preguntaEditada
      ? () => api.actualizarPregunta(preguntaEditada.id, carga)
      : () => api.crearPregunta(carga)
    void ejecutar(accion, preguntaEditada ? "Pregunta actualizada." : "Pregunta agregada.").then((exito) => {
      if (exito) {
        limpiarPregunta()
        definirModalPreguntaAbierto(false)
      }
    })
  }

  if (cargando && usuarios.length === 0) return <CargandoPagina etiqueta="Cargando administración…" />
  if (mensajeError && usuarios.length === 0) return <EstadoError mensaje={mensajeError} alReintentar={() => definirIntento((valor) => valor + 1)} />

  return (
    <div className="rejilla-contenido">
      <div className="mb-6 flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
        <div>
          <Insignia variante="secundaria" className="mb-3">Panel protegido</Insignia>
          <h1 className="text-3xl font-bold tracking-tight sm:text-4xl">Administración de Mi Ruta</h1>
          <p className="mt-2 max-w-2xl text-sm text-muted-foreground">Gestiona cuentas, carreras y la base de preguntas del sistema experto.</p>
        </div>
        <div className="flex gap-2">
          <Boton comoHijo variante="contorno"><Link to="/historial"><Historial aria-hidden="true" />Historial completo</Link></Boton>
          <Boton type="button" variante="fantasma" onClick={() => definirIntento((valor) => valor + 1)}><Recargar aria-hidden="true" />Actualizar</Boton>
        </div>
      </div>

      <div className="mb-6 flex flex-wrap gap-2" role="tablist" aria-label="Secciones administrativas">
        {([
          ["usuarios", "Usuarios", Usuarios],
          ["carreras", "Carreras", Portafolio],
          ["preguntas", "Preguntas", Libro],
          ["configuracion", "Configuración", Configuracion],
        ] as const).map(([clave, etiqueta, Icono]) => (
          <Boton key={clave} type="button" variante={seccion === clave ? "predeterminada" : "contorno"} onClick={() => definirSeccion(clave)}><Icono aria-hidden="true" />{etiqueta}</Boton>
        ))}
      </div>

      {mensajeError && <Alerta variante="destructiva" className="mb-5"><DescripcionAlerta>{mensajeError}</DescripcionAlerta></Alerta>}
      {mensajeExito && <Alerta variante="informativa" className="mb-5"><DescripcionAlerta>{mensajeExito}</DescripcionAlerta></Alerta>}

      {seccion === "usuarios" && (
        <div className="space-y-6">
          <div className="flex justify-end"><Boton type="button" onClick={() => { definirFormularioUsuario(usuarioVacio); definirModalUsuarioAbierto(true) }}><Suma aria-hidden="true" />Crear usuario</Boton></div>
          <Dialogo open={modalUsuarioAbierto} onOpenChange={(abierto) => { definirModalUsuarioAbierto(abierto); if (!abierto) definirFormularioUsuario(usuarioVacio) }}>
            <ContenidoDialogo>
              <EncabezadoDialogo><TituloDialogo>Crear usuario</TituloDialogo><DescripcionDialogo>La contraseña debe tener entre 8 y 128 caracteres e incluir letras y números.</DescripcionDialogo></EncabezadoDialogo>
              <form className="grid gap-4 md:grid-cols-2" onSubmit={guardarUsuario}>
              <div className="space-y-2"><Etiqueta htmlFor="nombre-usuario">Nombre completo</Etiqueta><Entrada id="nombre-usuario" required minLength={2} maxLength={120} value={formularioUsuario.nombreCompleto} onChange={(evento) => definirFormularioUsuario({...formularioUsuario, nombreCompleto:evento.target.value})} /></div>
              <div className="space-y-2"><Etiqueta htmlFor="correo-usuario">Correo electrónico</Etiqueta><Entrada id="correo-usuario" type="email" required maxLength={254} value={formularioUsuario.correo} onChange={(evento) => definirFormularioUsuario({...formularioUsuario, correo:evento.target.value})} /></div>
              <div className="space-y-2"><Etiqueta htmlFor="contrasena-usuario">Contraseña inicial</Etiqueta><Entrada id="contrasena-usuario" type="password" required minLength={8} maxLength={128} autoComplete="new-password" value={formularioUsuario.contrasena} onChange={(evento) => definirFormularioUsuario({...formularioUsuario, contrasena:evento.target.value})} /></div>
              <div className="space-y-2"><Etiqueta htmlFor="rol-usuario">Rol</Etiqueta><select id="rol-usuario" className="h-10 w-full rounded-md border bg-card px-3 text-sm" value={formularioUsuario.rol} onChange={(evento) => definirFormularioUsuario({...formularioUsuario, rol:evento.target.value as RolUsuario})}><option value="usuario">Usuario</option><option value="administrador">Administrador</option></select></div>
              <div className="flex justify-end gap-2 md:col-span-2"><CerrarDialogo asChild><Boton type="button" variante="fantasma">Cancelar</Boton></CerrarDialogo><Boton type="submit" disabled={procesando}><Suma aria-hidden="true" />Crear usuario</Boton></div>
              </form>
            </ContenidoDialogo>
          </Dialogo>

          <Tarjeta className="overflow-hidden">
            <EncabezadoTarjeta><TituloTarjeta>Usuarios registrados</TituloTarjeta><DescripcionTarjeta>Controla el acceso, asigna roles o establece una contraseña nueva.</DescripcionTarjeta></EncabezadoTarjeta>
            <Tabla className="min-w-[1080px]"><EncabezadoTabla><FilaTabla><CabeceraTabla>Nombre</CabeceraTabla><CabeceraTabla>Correo</CabeceraTabla><CabeceraTabla>Rol</CabeceraTabla><CabeceraTabla>Evaluaciones</CabeceraTabla><CabeceraTabla>Estado</CabeceraTabla><CabeceraTabla>Cambiar contraseña</CabeceraTabla></FilaTabla></EncabezadoTabla><CuerpoTabla>
              {usuarios.map((usuario) => <FilaTabla key={usuario.id}><CeldaTabla className="font-medium">{usuario.nombre_completo}</CeldaTabla><CeldaTabla>{usuario.correo}</CeldaTabla><CeldaTabla><select className="rounded-md border bg-card px-2 py-1" value={usuario.rol} disabled={procesando} onChange={(evento) => cambiarUsuario(usuario, "rol", evento.target.value as RolUsuario)}><option value="usuario">Usuario</option><option value="administrador">Administrador</option></select></CeldaTabla><CeldaTabla>{usuario.total_evaluaciones ?? 0}</CeldaTabla><CeldaTabla><Boton type="button" tamano="pequeno" variante={usuario.activo ? "contorno" : "destructiva"} disabled={procesando} onClick={() => cambiarUsuario(usuario, "activo", !usuario.activo)}>{usuario.activo ? "Activo" : "Inactivo"}</Boton></CeldaTabla><CeldaTabla><div className="flex min-w-72 gap-2"><Entrada type="password" minLength={8} maxLength={128} autoComplete="new-password" aria-label={`Nueva contraseña para ${usuario.nombre_completo}`} placeholder="Nueva contraseña" value={contrasenasUsuario[usuario.id] ?? ""} onChange={(evento) => definirContrasenasUsuario((actuales) => ({...actuales, [usuario.id]:evento.target.value}))} /><Boton type="button" tamano="pequeno" variante="contorno" disabled={procesando || (contrasenasUsuario[usuario.id]?.length ?? 0) < 8} onClick={() => cambiarContrasenaUsuario(usuario)}><Llave aria-hidden="true" />Cambiar</Boton></div></CeldaTabla></FilaTabla>)}
            </CuerpoTabla></Tabla>
          </Tarjeta>
        </div>
      )}

      {seccion === "carreras" && (
        <div className="space-y-6">
          <div className="flex justify-end"><Boton type="button" onClick={() => { definirFormularioCarrera(carreraVacia); definirModalCarreraAbierto(true) }}><Suma aria-hidden="true" />Agregar carrera</Boton></div>
          <Dialogo open={modalCarreraAbierto} onOpenChange={(abierto) => { definirModalCarreraAbierto(abierto); if (!abierto) definirFormularioCarrera(carreraVacia) }}>
            <ContenidoDialogo>
              <EncabezadoDialogo><TituloDialogo>{formularioCarrera.id ? "Editar carrera" : "Agregar carrera"}</TituloDialogo><DescripcionDialogo>Después podrás asociarla con opciones al crear o editar preguntas.</DescripcionDialogo></EncabezadoDialogo>
              <form className="space-y-4" onSubmit={guardarCarrera}>
            <div className="space-y-2"><Etiqueta htmlFor="nombre-carrera">Nombre</Etiqueta><Entrada id="nombre-carrera" required value={formularioCarrera.nombre} onChange={(evento) => definirFormularioCarrera({...formularioCarrera, nombre:evento.target.value})} /></div>
            <div className="space-y-2"><Etiqueta htmlFor="descripcion-carrera">Descripción</Etiqueta><textarea id="descripcion-carrera" required className="min-h-24 w-full rounded-md border bg-card p-3 text-sm" value={formularioCarrera.descripcion} onChange={(evento) => definirFormularioCarrera({...formularioCarrera, descripcion:evento.target.value})} /></div>
            <div className="space-y-2"><Etiqueta htmlFor="color-carrera">Color</Etiqueta><Entrada id="color-carrera" type="color" value={formularioCarrera.color} onChange={(evento) => definirFormularioCarrera({...formularioCarrera, color:evento.target.value})} /></div>
            <div className="space-y-2"><Etiqueta htmlFor="habilidades-carrera">Habilidades (una por línea)</Etiqueta><textarea id="habilidades-carrera" required className="min-h-24 w-full rounded-md border bg-card p-3 text-sm" value={formularioCarrera.habilidades} onChange={(evento) => definirFormularioCarrera({...formularioCarrera, habilidades:evento.target.value})} /></div>
            <div className="space-y-2"><Etiqueta htmlFor="pasos-carrera">Próximos pasos (uno por línea)</Etiqueta><textarea id="pasos-carrera" required className="min-h-24 w-full rounded-md border bg-card p-3 text-sm" value={formularioCarrera.proximosPasos} onChange={(evento) => definirFormularioCarrera({...formularioCarrera, proximosPasos:evento.target.value})} /></div>
            <div className="flex justify-end gap-2"><CerrarDialogo asChild><Boton type="button" variante="fantasma">Cancelar</Boton></CerrarDialogo><Boton type="submit" disabled={procesando}><Guardar aria-hidden="true" />Guardar</Boton></div>
              </form>
            </ContenidoDialogo>
          </Dialogo>
          <div className="space-y-3">{carreras.map((carrera) => <Tarjeta key={carrera.id}><ContenidoTarjeta className="flex items-start justify-between gap-4 p-5"><div><div className="flex items-center gap-2"><span className="size-3 rounded-full" style={{backgroundColor:carrera.color}} /><h2 className="font-semibold">{carrera.nombre}</h2><Insignia variante={carrera.activa ? "secundaria" : "aviso"}>{carrera.activa ? "Activa" : "Inactiva"}</Insignia></div><p className="mt-2 text-sm text-muted-foreground">{carrera.descripcion_breve}</p></div><div className="flex shrink-0 gap-2"><Boton type="button" tamano="pequeno" variante="contorno" onClick={() => editarCarrera(carrera)}><Editar aria-hidden="true" />Editar</Boton><Boton type="button" tamano="pequeno" variante="fantasma" onClick={() => void ejecutar(() => api.actualizarCarrera(carrera.id,{activa:!carrera.activa}), "Estado de carrera actualizado.")}>{carrera.activa ? "Desactivar" : "Activar"}</Boton></div></ContenidoTarjeta></Tarjeta>)}</div>
        </div>
      )}

      {seccion === "preguntas" && (
        <div className="space-y-6">
          <div className="flex justify-end"><Boton type="button" onClick={() => prepararPregunta()}><Suma aria-hidden="true" />Agregar pregunta</Boton></div>
          <Dialogo open={modalPreguntaAbierto} onOpenChange={(abierto) => { definirModalPreguntaAbierto(abierto); if (!abierto) limpiarPregunta() }}>
            <ContenidoDialogo className="max-w-5xl">
              <EncabezadoDialogo><TituloDialogo>{preguntaEditada ? "Editar pregunta" : "Agregar pregunta"}</TituloDialogo><DescripcionDialogo>Define el texto y una opción por cada carrera que quieras puntuar.</DescripcionDialogo></EncabezadoDialogo>
              <form className="space-y-5" onSubmit={guardarPregunta}>
            <div className="grid gap-4 sm:grid-cols-[1fr_220px]"><div className="space-y-2"><Etiqueta htmlFor="texto-pregunta">Pregunta</Etiqueta><Entrada id="texto-pregunta" required value={textoPregunta} onChange={(evento) => definirTextoPregunta(evento.target.value)} /></div><div className="space-y-2"><Etiqueta htmlFor="categoria-pregunta">Categoría</Etiqueta><select id="categoria-pregunta" className="h-10 w-full rounded-md border bg-card px-3 text-sm" value={categoriaPregunta} onChange={(evento) => definirCategoriaPregunta(evento.target.value)}><option value="intereses">Intereses</option><option value="habilidades">Habilidades</option><option value="materias">Materias favoritas</option></select></div></div>
            {opcionesPregunta.length === 0 ? <Boton type="button" variante="contorno" onClick={() => prepararPregunta(preguntaEditada ?? undefined)}><Suma aria-hidden="true" />Preparar opciones</Boton> : <div className="grid gap-4 lg:grid-cols-2">{opcionesPregunta.map((opcion) => { const carrera = carreras.find((elemento) => elemento.id === opcion.carrera_id); const idTexto = `texto-opcion-${opcion.carrera_id}`; const idRazon = `razon-opcion-${opcion.carrera_id}`; const idPuntos = `puntos-opcion-${opcion.carrera_id}`; return <div key={opcion.carrera_id} className="space-y-3 rounded-lg border p-4"><h3 className="font-semibold">{carrera?.nombre}</h3><div className="space-y-1"><Etiqueta htmlFor={idTexto}>Texto de la respuesta</Etiqueta><Entrada id={idTexto} placeholder="Respuesta que verá el usuario" value={opcion.texto} onChange={(evento) => cambiarOpcion(opcion.carrera_id,"texto",evento.target.value)} /></div><div className="space-y-1"><Etiqueta htmlFor={idRazon}>Motivo de afinidad</Etiqueta><Entrada id={idRazon} placeholder="Explicación de la relación con la carrera" value={opcion.razon} onChange={(evento) => cambiarOpcion(opcion.carrera_id,"razon",evento.target.value)} /></div><div className="space-y-1"><Etiqueta htmlFor={idPuntos}>Puntos</Etiqueta><Entrada id={idPuntos} type="number" min={1} max={100} value={opcion.puntos} onChange={(evento) => cambiarOpcion(opcion.carrera_id,"puntos",evento.target.value)} /></div></div>})}</div>}
            <div className="flex justify-end gap-2"><CerrarDialogo asChild><Boton type="button" variante="fantasma">Cancelar</Boton></CerrarDialogo><Boton type="submit" disabled={procesando || opcionesPregunta.length === 0}><Guardar aria-hidden="true" />Guardar pregunta</Boton></div>
              </form>
            </ContenidoDialogo>
          </Dialogo>
          <div className="grid gap-3">{preguntas.map((pregunta) => <Tarjeta key={pregunta.id}><ContenidoTarjeta className="flex flex-col justify-between gap-4 p-5 sm:flex-row sm:items-center"><div><div className="flex flex-wrap items-center gap-2"><Insignia variante="contorno">{pregunta.categoria}</Insignia><Insignia variante={pregunta.activa ? "secundaria" : "aviso"}>{pregunta.activa ? "Activa" : "Inactiva"}</Insignia><span className="text-xs text-muted-foreground">{pregunta.opciones.filter((opcion) => opcion.activa).length} opciones</span></div><h2 className="mt-2 font-semibold">{pregunta.orden}. {pregunta.texto}</h2></div><div className="flex shrink-0 gap-2"><Boton type="button" tamano="pequeno" variante="contorno" onClick={() => prepararPregunta(pregunta)}><Editar aria-hidden="true" />Editar</Boton><Boton type="button" tamano="pequeno" variante="fantasma" onClick={() => void ejecutar(() => pregunta.activa ? api.desactivarPregunta(pregunta.id) : api.actualizarPregunta(pregunta.id,{activa:true}), "Estado de pregunta actualizado.")}>{pregunta.activa ? "Desactivar" : "Activar"}</Boton></div></ContenidoTarjeta></Tarjeta>)}</div>
        </div>
      )}

      {seccion === "configuracion" && configuracion && (
        <Tarjeta>
          <EncabezadoTarjeta>
            <TituloTarjeta>Orden del cuestionario</TituloTarjeta>
            <DescripcionTarjeta>Define si todas las personas reciben las preguntas y sus respuestas en el orden configurado o en un orden diferente en cada carga.</DescripcionTarjeta>
          </EncabezadoTarjeta>
          <ContenidoTarjeta className="grid gap-5 md:grid-cols-2">
            <div className="space-y-2 rounded-lg border p-4">
              <Etiqueta htmlFor="orden-preguntas">Preguntas</Etiqueta>
              <select
                id="orden-preguntas"
                className="h-10 w-full rounded-md border bg-card px-3 text-sm"
                value={configuracion.preguntas_aleatorias ? "aleatorio" : "fijo"}
                disabled={procesando}
                onChange={(evento) => void ejecutar(
                  () => api.actualizarConfiguracionCuestionario({ preguntas_aleatorias: evento.target.value === "aleatorio" }),
                  "Orden de preguntas actualizado.",
                )}
              >
                <option value="fijo">Orden configurado</option>
                <option value="aleatorio">Orden aleatorio</option>
              </select>
              <p className="text-xs leading-relaxed text-muted-foreground">En modo aleatorio cambia la secuencia, pero se conservan las mismas preguntas.</p>
            </div>
            <div className="space-y-2 rounded-lg border p-4">
              <Etiqueta htmlFor="orden-opciones">Opciones de respuesta</Etiqueta>
              <select
                id="orden-opciones"
                className="h-10 w-full rounded-md border bg-card px-3 text-sm"
                value={configuracion.opciones_aleatorias ? "aleatorio" : "fijo"}
                disabled={procesando}
                onChange={(evento) => void ejecutar(
                  () => api.actualizarConfiguracionCuestionario({ opciones_aleatorias: evento.target.value === "aleatorio" }),
                  "Orden de opciones actualizado.",
                )}
              >
                <option value="fijo">Orden configurado</option>
                <option value="aleatorio">Orden aleatorio</option>
              </select>
              <p className="text-xs leading-relaxed text-muted-foreground">Cada pregunta mezcla sus opciones de manera independiente.</p>
            </div>
          </ContenidoTarjeta>
        </Tarjeta>
      )}
    </div>
  )
}
