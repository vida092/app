from __future__ import annotations
from datetime import datetime
from typing import Dict, List, Optional
from pydantic import BaseModel


class AlertaClinicaSchema(BaseModel):
    alert_id: str
    nss: str
    tipo: Optional[str] = None
    severidad: Optional[str] = None
    indicador_afectado: Optional[str] = None
    descripcion: Optional[str] = None
    fecha_generada: Optional[datetime] = None
    atendida: bool = False
    fecha_atencion: Optional[datetime] = None

    model_config = {"from_attributes": True}


class AlertListResponse(BaseModel):
    items: List[AlertaClinicaSchema]
    total: int
    resumen: Dict[str, int]


class AttendAlertResponse(BaseModel):
    alert_id: str
    atendida: bool
    fecha_atencion: datetime
