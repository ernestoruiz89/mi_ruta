from __future__ import annotations

import sqlite3

from flask_cors import CORS
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import event
from sqlalchemy.engine import Engine


bd = SQLAlchemy()
migraciones = Migrate()
cors = CORS()


@event.listens_for(Engine, "connect")
def _activar_claves_foraneas_sqlite(conexion_dbapi, _registro_conexion) -> None:
    """SQLite requiere activar las claves foráneas en cada conexión."""
    if isinstance(conexion_dbapi, sqlite3.Connection):
        cursor = conexion_dbapi.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()
