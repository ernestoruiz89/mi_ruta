from __future__ import annotations

from sqlalchemy import CheckConstraint, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .extensiones import bd


class Carrera(bd.Model):
    __tablename__ = "carreras"

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(bd.String(60), nullable=False, unique=True)
    nombre: Mapped[str] = mapped_column(bd.String(120), nullable=False, unique=True)
    descripcion: Mapped[str] = mapped_column(bd.Text, nullable=False)
    color: Mapped[str] = mapped_column(bd.String(20), nullable=False)
    habilidades: Mapped[list[str]] = mapped_column(bd.JSON, nullable=False, default=list)
    proximos_pasos: Mapped[list[str]] = mapped_column(bd.JSON, nullable=False, default=list)
    orden: Mapped[int] = mapped_column(bd.Integer, nullable=False, unique=True)
    activa: Mapped[bool] = mapped_column(bd.Boolean, nullable=False, default=True)

    reglas: Mapped[list["Regla"]] = relationship(back_populates="carrera")

    __table_args__ = (CheckConstraint("orden > 0", name="ck_carrera_orden_positivo"),)


class Pregunta(bd.Model):
    __tablename__ = "preguntas"

    id: Mapped[int] = mapped_column(primary_key=True)
    clave: Mapped[str] = mapped_column(bd.String(80), nullable=False, unique=True)
    texto: Mapped[str] = mapped_column(bd.String(300), nullable=False)
    categoria: Mapped[str] = mapped_column(bd.String(30), nullable=False)
    orden: Mapped[int] = mapped_column(bd.Integer, nullable=False, unique=True)
    version: Mapped[str] = mapped_column(bd.String(30), nullable=False, default="1.0")
    activa: Mapped[bool] = mapped_column(bd.Boolean, nullable=False, default=True)

    opciones: Mapped[list["Opcion"]] = relationship(
        back_populates="pregunta", cascade="all, delete-orphan", order_by="Opcion.orden"
    )

    __table_args__ = (
        CheckConstraint(
            "categoria IN ('intereses', 'habilidades', 'materias')",
            name="ck_pregunta_categoria",
        ),
        CheckConstraint("orden > 0", name="ck_pregunta_orden_positivo"),
    )


class Opcion(bd.Model):
    __tablename__ = "opciones"

    id: Mapped[int] = mapped_column(primary_key=True)
    pregunta_id: Mapped[int] = mapped_column(
        bd.ForeignKey("preguntas.id", ondelete="CASCADE"), nullable=False, index=True
    )
    clave: Mapped[str] = mapped_column(bd.String(100), nullable=False)
    texto: Mapped[str] = mapped_column(bd.String(300), nullable=False)
    orden: Mapped[int] = mapped_column(bd.Integer, nullable=False)
    activa: Mapped[bool] = mapped_column(bd.Boolean, nullable=False, default=True)

    pregunta: Mapped[Pregunta] = relationship(back_populates="opciones")
    reglas: Mapped[list["Regla"]] = relationship(
        back_populates="opcion", cascade="all, delete-orphan"
    )

    __table_args__ = (
        UniqueConstraint("pregunta_id", "clave", name="uq_opcion_pregunta_clave"),
        UniqueConstraint("pregunta_id", "orden", name="uq_opcion_pregunta_orden"),
        CheckConstraint("orden > 0", name="ck_opcion_orden_positivo"),
    )


class Regla(bd.Model):
    __tablename__ = "reglas"

    id: Mapped[int] = mapped_column(primary_key=True)
    opcion_id: Mapped[int] = mapped_column(
        bd.ForeignKey("opciones.id", ondelete="CASCADE"), nullable=False, index=True
    )
    carrera_id: Mapped[int] = mapped_column(
        bd.ForeignKey("carreras.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    puntos: Mapped[int] = mapped_column(bd.Integer, nullable=False)
    razon: Mapped[str] = mapped_column(bd.String(500), nullable=False)

    opcion: Mapped[Opcion] = relationship(back_populates="reglas")
    carrera: Mapped[Carrera] = relationship(back_populates="reglas")

    __table_args__ = (
        UniqueConstraint("opcion_id", "carrera_id", name="uq_regla_opcion_carrera"),
        CheckConstraint("puntos > 0", name="ck_regla_puntos_positivos"),
    )


class ConfiguracionCuestionario(bd.Model):
    __tablename__ = "configuracion_cuestionario"

    id: Mapped[int] = mapped_column(primary_key=True, default=1)
    preguntas_aleatorias: Mapped[bool] = mapped_column(
        bd.Boolean, nullable=False, default=False
    )
    opciones_aleatorias: Mapped[bool] = mapped_column(
        bd.Boolean, nullable=False, default=False
    )
