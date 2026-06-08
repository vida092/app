import uuid
import enum
from sqlalchemy import (
    Column, String, Integer, Boolean, JSON, Date, DateTime,
    ForeignKey, func
)
from sqlalchemy.orm import relationship
from app.db.session import Base


# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------

class Severidad(str, enum.Enum):
    ROJA = "ROJA"
    NARANJA = "NARANJA"
    AMARILLA = "AMARILLA"
    VERDE = "VERDE"


class TipoVista(str, enum.Enum):
    PRE_CONSULTA = "PRE_CONSULTA"
    NARRATIVO = "NARRATIVO"
    RADAR = "RADAR"


# ---------------------------------------------------------------------------
# Modelos
# ---------------------------------------------------------------------------

class PatientSnapshot(Base):
    """Estado clínico actual del paciente (lectura del JSON sintético)."""

    __tablename__ = "clinical_snapshots"

    # Llave primaria
    nss = Column(String(11), primary_key=True, index=True)

    # Demográficos
    curp_sintetico = Column(String(18), unique=True, index=True)
    nombre = Column(String)
    primer_apellido = Column(String)
    segundo_apellido = Column(String)
    nombre_completo = Column(String)
    fecha_nacimiento = Column(Date)
    edad = Column(Integer)
    sexo = Column(String(1))
    entidad_federativa = Column(String)
    municipio = Column(String)

    # Perfil clínico
    cie10_principal = Column(String, index=True)
    perfil_clinico = Column(String)
    dias_sin_consulta = Column(Integer)
    es_paciente_invisible = Column(Boolean, default=False)

    # Unidad
    clave_clues = Column(String)
    nombre_unidad = Column(String)
    tipo_derechohabiente = Column(String)
    grupo_sanguineo = Column(String)
    telefono = Column(String)
    fecha_alta_padron = Column(Date)

    # Bloques JSON
    diagnosticos = Column(JSON)
    consultas = Column(JSON)
    mediciones = Column(JSON)
    recetas = Column(JSON)
    medicamentos = Column(JSON)
    laboratorios = Column(JSON)
    observaciones = Column(JSON)

    # Metadatos
    ultima_actualizacion = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relaciones
    alertas = relationship("AlertaClinica", back_populates="patient", lazy="select")
    narrativas = relationship("NarrativaClinica", back_populates="patient", lazy="select")


class AlertaClinica(Base):
    """Alerta generada por el agente de alertas (Agente 3)."""

    __tablename__ = "alertas_clinicas"

    alert_id = Column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    nss = Column(
        String(11), ForeignKey("clinical_snapshots.nss"), nullable=False, index=True
    )
    tipo = Column(String)
    severidad = Column(String, index=True)          # ROJA | NARANJA | AMARILLA | VERDE
    indicador_afectado = Column(String)
    descripcion = Column(String)
    fecha_generada = Column(DateTime(timezone=True), server_default=func.now())
    atendida = Column(Boolean, default=False, index=True)
    fecha_atencion = Column(DateTime(timezone=True), nullable=True)

    patient = relationship("PatientSnapshot", back_populates="alertas")


class NarrativaClinica(Base):
    """Narrativa generada por el LLM (Agente 5). No se sobreescribe — es historial."""

    __tablename__ = "narrativas_clinicas"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    nss = Column(
        String(11), ForeignKey("clinical_snapshots.nss"), nullable=False, index=True
    )
    tipo_vista = Column(String)     # PRE_CONSULTA | NARRATIVO | RADAR
    contenido = Column(String)
    fecha_generada = Column(DateTime(timezone=True), server_default=func.now())

    patient = relationship("PatientSnapshot", back_populates="narrativas")
