from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import CheckConstraint, Index, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from werkzeug.security import check_password_hash, generate_password_hash

from .extensiones import bd


def ahora_utc() -> datetime:
    return datetime.now(timezone.utc)


class Usuario(bd.Model):
    __tablename__ = "usuarios"
    id: Mapped[int] = mapped_column(primary_key=True)
    nombre_completo: Mapped[str] = mapped_column(bd.String(120), nullable=False)
    correo: Mapped[str] = mapped_column(bd.String(254), nullable=False, unique=True, index=True)
    contrasena_hash: Mapped[str] = mapped_column(bd.String(255), nullable=False)
    rol: Mapped[str] = mapped_column(bd.String(20), nullable=False, default="usuario")
    activo: Mapped[bool] = mapped_column(bd.Boolean, nullable=False, default=True)
    fecha_creacion: Mapped[datetime] = mapped_column(bd.DateTime(timezone=True), nullable=False, default=ahora_utc)
    ultimo_acceso: Mapped[datetime | None] = mapped_column(bd.DateTime(timezone=True))
    evaluaciones: Mapped[list["Evaluacion"]] = relationship(back_populates="usuario")
    __table_args__ = (
        CheckConstraint("rol IN ('usuario', 'administrador')", name="ck_usuario_rol"),
        CheckConstraint("length(nombre_completo) BETWEEN 2 AND 120", name="ck_usuario_nombre_longitud"),
    )

    def definir_contrasena(self, contrasena: str) -> None:
        self.contrasena_hash = generate_password_hash(contrasena)

    def verificar_contrasena(self, contrasena: str) -> bool:
        return check_password_hash(self.contrasena_hash, contrasena)


class Estudiante(bd.Model):
    __tablename__ = "estudiantes"
    id: Mapped[int] = mapped_column(primary_key=True)
    nombre_completo: Mapped[str] = mapped_column(bd.String(120), nullable=False)
    correo: Mapped[str | None] = mapped_column(bd.String(254))
    edad: Mapped[int | None] = mapped_column(bd.Integer)
    nivel_educativo: Mapped[str | None] = mapped_column(bd.String(80))
    fecha_creacion: Mapped[datetime] = mapped_column(bd.DateTime(timezone=True), nullable=False, default=ahora_utc)
    evaluaciones: Mapped[list["Evaluacion"]] = relationship(back_populates="estudiante")


class Evaluacion(bd.Model):
    __tablename__ = "evaluaciones"
    id: Mapped[int] = mapped_column(primary_key=True)
    codigo: Mapped[str] = mapped_column(bd.String(32), nullable=False, unique=True)
    estudiante_id: Mapped[int] = mapped_column(bd.ForeignKey("estudiantes.id", ondelete="RESTRICT"), nullable=False, index=True)
    usuario_id: Mapped[int | None] = mapped_column(bd.ForeignKey("usuarios.id", ondelete="SET NULL"), nullable=True, index=True)
    carrera_origen_recomendada_id: Mapped[int] = mapped_column(bd.Integer, nullable=False)
    version_cuestionario: Mapped[str] = mapped_column(bd.String(30), nullable=False)
    estado: Mapped[str] = mapped_column(bd.String(20), nullable=False, default="completada")
    es_empate: Mapped[bool] = mapped_column(bd.Boolean, nullable=False, default=False)
    explicacion: Mapped[str] = mapped_column(bd.Text, nullable=False)
    aviso: Mapped[str] = mapped_column(bd.Text, nullable=False)
    fecha_creacion: Mapped[datetime] = mapped_column(bd.DateTime(timezone=True), nullable=False, default=ahora_utc, index=True)
    estudiante: Mapped[Estudiante] = relationship(back_populates="evaluaciones")
    usuario: Mapped[Usuario | None] = relationship(back_populates="evaluaciones")
    respuestas: Mapped[list["Respuesta"]] = relationship(back_populates="evaluacion", cascade="all, delete-orphan")
    puntajes: Mapped[list["PuntajeEvaluacion"]] = relationship(back_populates="evaluacion", cascade="all, delete-orphan", order_by="PuntajeEvaluacion.posicion")
    evidencias: Mapped[list["Evidencia"]] = relationship(back_populates="evaluacion", cascade="all, delete-orphan")
    __table_args__ = (Index("ix_evaluacion_fecha_id", "fecha_creacion", "id"),)


class Respuesta(bd.Model):
    __tablename__ = "respuestas"
    id: Mapped[int] = mapped_column(primary_key=True)
    evaluacion_id: Mapped[int] = mapped_column(bd.ForeignKey("evaluaciones.id", ondelete="CASCADE"), nullable=False, index=True)
    pregunta_origen_id: Mapped[int] = mapped_column(bd.Integer, nullable=False)
    opcion_origen_id: Mapped[int] = mapped_column(bd.Integer, nullable=False)
    texto_pregunta: Mapped[str] = mapped_column(bd.String(300), nullable=False)
    texto_opcion: Mapped[str] = mapped_column(bd.String(300), nullable=False)
    categoria: Mapped[str] = mapped_column(bd.String(30), nullable=False)
    evaluacion: Mapped[Evaluacion] = relationship(back_populates="respuestas")
    evidencias: Mapped[list["Evidencia"]] = relationship(back_populates="respuesta")
    __table_args__ = (UniqueConstraint("evaluacion_id", "pregunta_origen_id", name="uq_respuesta_evaluacion_pregunta"),)


class PuntajeEvaluacion(bd.Model):
    __tablename__ = "puntajes_evaluacion"
    id: Mapped[int] = mapped_column(primary_key=True)
    evaluacion_id: Mapped[int] = mapped_column(bd.ForeignKey("evaluaciones.id", ondelete="CASCADE"), nullable=False, index=True)
    carrera_origen_id: Mapped[int] = mapped_column(bd.Integer, nullable=False)
    puntaje: Mapped[int] = mapped_column(bd.Integer, nullable=False)
    puntaje_maximo: Mapped[int] = mapped_column(bd.Integer, nullable=False)
    afinidad: Mapped[float] = mapped_column(bd.Float, nullable=False)
    posicion: Mapped[int] = mapped_column(bd.Integer, nullable=False)
    es_superior: Mapped[bool] = mapped_column(bd.Boolean, nullable=False, default=False)
    carrera_slug: Mapped[str] = mapped_column(bd.String(60), nullable=False)
    carrera_nombre: Mapped[str] = mapped_column(bd.String(120), nullable=False)
    carrera_descripcion: Mapped[str] = mapped_column(bd.Text, nullable=False)
    carrera_color: Mapped[str] = mapped_column(bd.String(20), nullable=False)
    habilidades: Mapped[list[str]] = mapped_column(bd.JSON, nullable=False, default=list)
    proximos_pasos: Mapped[list[str]] = mapped_column(bd.JSON, nullable=False, default=list)
    evaluacion: Mapped[Evaluacion] = relationship(back_populates="puntajes")
    __table_args__ = (
        UniqueConstraint("evaluacion_id", "carrera_origen_id", name="uq_puntaje_evaluacion_carrera"),
        UniqueConstraint("evaluacion_id", "posicion", name="uq_puntaje_evaluacion_posicion"),
        CheckConstraint("puntaje >= 0", name="ck_puntaje_no_negativo"),
        CheckConstraint("puntaje_maximo > 0", name="ck_puntaje_maximo_positivo"),
        CheckConstraint("afinidad BETWEEN 0 AND 100", name="ck_puntaje_afinidad_rango"),
    )


class Evidencia(bd.Model):
    __tablename__ = "evidencias"
    id: Mapped[int] = mapped_column(primary_key=True)
    evaluacion_id: Mapped[int] = mapped_column(bd.ForeignKey("evaluaciones.id", ondelete="CASCADE"), nullable=False, index=True)
    respuesta_id: Mapped[int] = mapped_column(bd.ForeignKey("respuestas.id", ondelete="CASCADE"), nullable=False, index=True)
    regla_origen_id: Mapped[int] = mapped_column(bd.Integer, nullable=False)
    carrera_origen_id: Mapped[int] = mapped_column(bd.Integer, nullable=False)
    puntos: Mapped[int] = mapped_column(bd.Integer, nullable=False)
    razon: Mapped[str] = mapped_column(bd.String(500), nullable=False)
    texto_pregunta: Mapped[str] = mapped_column(bd.String(300), nullable=False)
    texto_opcion: Mapped[str] = mapped_column(bd.String(300), nullable=False)
    categoria: Mapped[str] = mapped_column(bd.String(30), nullable=False)
    orden_pregunta: Mapped[int] = mapped_column(bd.Integer, nullable=False)
    evaluacion: Mapped[Evaluacion] = relationship(back_populates="evidencias")
    respuesta: Mapped[Respuesta] = relationship(back_populates="evidencias")
    __table_args__ = (
        UniqueConstraint("evaluacion_id", "regla_origen_id", name="uq_evidencia_evaluacion_regla"),
        CheckConstraint("puntos > 0", name="ck_evidencia_puntos_positivos"),
    )
