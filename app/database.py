"""
Patrón Repositorio — capa de datos (Entrega 1).

PLACEHOLDER DE BASE DE DATOS
=============================
Por defecto usa SQLite (sin configuración extra), ideal para desarrollo local.

Para cambiar a PostgreSQL (recomendado para producción):
  1. pip install psycopg2-binary
  2. En .env: DATABASE_URL=postgresql://usuario:contraseña@localhost:5432/safecampus

Para MySQL:
  1. pip install pymysql
  2. En .env: DATABASE_URL=mysql+pymysql://usuario:contraseña@localhost:3306/safecampus

No es necesario cambiar nada más en el código — SQLAlchemy abstrae el motor.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
import app.config as config

_connect_args = {"check_same_thread": False} if "sqlite" in config.DATABASE_URL else {}

engine = create_engine(config.DATABASE_URL, connect_args=_connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
