from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Configuración de SQLite para el PoC
import os
_DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "analyt_ia.db")
SQLALCHEMY_DATABASE_URL = f"sqlite:///{os.path.abspath(_DB_PATH)}"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base es lo que tus modelos usarán para heredar
Base = declarative_base()