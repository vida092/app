from __future__ import annotations
from datetime import date, datetime
from typing import Any, List, Optional
from pydantic import BaseModel


# ---------------------------------------------------------------------------
# Paciente — lista paginada
# ---------------------------------------------------------------------------

class PatientSummary(BaseModel):
    nss: str
    nombre_completo: str
    cie10_principal: Optional[str] = None
    perfil_clinico: Optional[str] = None
    dias_sin_consulta: Optional[int] = None
    n_alertas_rojas: int = 0
    ultima_actualizacion: Optional[datetime] = None

    model_config = {"from_attributes": True}


class PatientListResponse(BaseModel):
    items: List[PatientSummary]
    total: int
    page: int
    total_pages: int


# ---------------------------------------------------------------------------
# Paciente — detalle completo
# ---------------------------------------------------------------------------

class PatientDetail(BaseModel):
    # Identificación
    nss: str
    curp_sintetico: Optional[str] = None
    nombre: Optional[str] = None
    primer_apellido: Optional[str] = None
    segundo_apellido: Optional[str] = None
    nombre_completo: Optional[str] = None
    fecha_nacimiento: Optional[date] = None
    edad: Optional[int] = None
    sexo: Optional[str] = None
    entidad_federativa: Optional[str] = None
    municipio: Optional[str] = None

    # Perfil clínico
    cie10_principal: Optional[str] = None
    perfil_clinico: Optional[str] = None
    dias_sin_consulta: Optional[int] = None
    es_paciente_invisible: Optional[bool] = None

    # Unidad
    clave_clues: Optional[str] = None
    nombre_unidad: Optional[str] = None
    tipo_derechohabiente: Optional[str] = None
    grupo_sanguineo: Optional[str] = None
    telefono: Optional[str] = None
    fecha_alta_padron: Optional[date] = None

    # Bloques JSON
    diagnosticos: Optional[Any] = None
    consultas: Optional[Any] = None
    mediciones: Optional[Any] = None
    recetas: Optional[Any] = None
    medicamentos: Optional[Any] = None
    laboratorios: Optional[Any] = None
    observaciones: Optional[Any] = None

    ultima_actualizacion: Optional[datetime] = None

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Historial
# ---------------------------------------------------------------------------

class AlertaHistorico(BaseModel):
    alert_id: str
    tipo: Optional[str] = None
    severidad: Optional[str] = None
    indicador_afectado: Optional[str] = None
    descripcion: Optional[str] = None
    fecha_generada: Optional[datetime] = None
    atendida: bool = False
    fecha_atencion: Optional[datetime] = None

    model_config = {"from_attributes": True}


class NarrativaHistorico(BaseModel):
    id: str
    tipo_vista: Optional[str] = None
    contenido: Optional[str] = None
    fecha_generada: Optional[datetime] = None

    model_config = {"from_attributes": True}


class PatientHistoryResponse(BaseModel):
    alertas_historico: List[AlertaHistorico]
    narrativas_previas: List[NarrativaHistorico]
