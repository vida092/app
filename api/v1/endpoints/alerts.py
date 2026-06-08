from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.v1.deps import get_db
from app.db.models import AlertaClinica
from app.schemas.alerts import AlertaClinicaSchema, AlertListResponse, AttendAlertResponse

router = APIRouter()

_SEVERIDADES = ["ROJA", "NARANJA", "AMARILLA", "VERDE"]



@router.get("", response_model=AlertListResponse)
def list_alerts(
    severidad: Optional[str] = Query(
        None,
        description="Filtra por severidad. Acepta múltiples valores separados por coma: ROJA,NARANJA",
    ),
    atendida: bool = Query(False, description="true para alertas atendidas, false para pendientes"),
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db),
):
    """Alertas de toda la población, ordenadas por severidad."""
    query = db.query(AlertaClinica).filter(AlertaClinica.atendida == atendida)

    if severidad:
        severidades = [s.strip().upper() for s in severidad.split(",")]
        query = query.filter(AlertaClinica.severidad.in_(severidades))

    # Orden: ROJA primero
    severidad_order = {"ROJA": 0, "NARANJA": 1, "AMARILLA": 2, "VERDE": 3}
    alertas = query.all()
    alertas.sort(key=lambda a: severidad_order.get(a.severidad or "", 9))
    alertas = alertas[:limit]

    total = query.count()

    # Resumen por severidad 
    resumen = {s: 0 for s in _SEVERIDADES}
    for a in query.all():
        if a.severidad in resumen:
            resumen[a.severidad] += 1

    return AlertListResponse(
        items=[AlertaClinicaSchema.model_validate(a) for a in alertas],
        total=total,
        resumen=resumen,
    )




@router.patch("/{alert_id}/attend", response_model=AttendAlertResponse)
def attend_alert(alert_id: str, db: Session = Depends(get_db)):
    """Marca una alerta como atendida por el médico."""
    alerta = db.query(AlertaClinica).filter(AlertaClinica.alert_id == alert_id).first()
    if not alerta:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Alerta {alert_id} no encontrada.",
        )
    if alerta.atendida:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="La alerta ya fue atendida previamente.",
        )

    ahora = datetime.now(timezone.utc)
    alerta.atendida = True
    alerta.fecha_atencion = ahora
    db.commit()
    db.refresh(alerta)

    return AttendAlertResponse(
        alert_id=alerta.alert_id,
        atendida=True,
        fecha_atencion=ahora,
    )
