from datetime import date
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.v1.deps import get_db
from app.db.models import AlertaClinica, NarrativaClinica, PatientSnapshot
from app.schemas.patients import (
    PatientDetail,
    PatientHistoryResponse,
    PatientListResponse,
    PatientSummary,
    AlertaHistorico,
    NarrativaHistorico,
)

router = APIRouter()




@router.get("", response_model=PatientListResponse)
def list_patients(
    severidad: Optional[str] = Query(
        None,
        description="Filtra por severidad de alertas activas. Acepta múltiples valores separados por coma: ROJA,NARANJA",
    ),
    diagnostico: Optional[str] = Query(None, description="Código CIE-10 (ej. E11, I10)"),
    sin_consulta_dias: Optional[int] = Query(None, description="Solo pacientes con más de N días sin consulta"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    order_by: str = Query(
        "n_alertas_rojas",
        description="Opciones: dias_sin_consulta | n_alertas_rojas | ultima_actualizacion",
    ),
    db: Session = Depends(get_db),
):
    # Subquery: conteo de alertas ROJAS no atendidas por paciente
    alertas_rojas_sq = (
        db.query(
            AlertaClinica.nss,
            func.count(AlertaClinica.alert_id).label("n_alertas_rojas"),
        )
        .filter(AlertaClinica.severidad == "ROJA", AlertaClinica.atendida == False)
        .group_by(AlertaClinica.nss)
        .subquery()
    )

    query = db.query(
        PatientSnapshot,
        func.coalesce(alertas_rojas_sq.c.n_alertas_rojas, 0).label("n_alertas_rojas"),
    ).outerjoin(alertas_rojas_sq, PatientSnapshot.nss == alertas_rojas_sq.c.nss)

    # Filtro: diagnóstico CIE-10
    if diagnostico:
        query = query.filter(PatientSnapshot.cie10_principal == diagnostico)

    # Filtro: días sin consulta
    if sin_consulta_dias is not None:
        query = query.filter(PatientSnapshot.dias_sin_consulta > sin_consulta_dias)

    # Filtro: severidad (requiere join con alertas) (la tabla alertas no existe al día 4 de junio)
    if severidad:
        severidades = [s.strip().upper() for s in severidad.split(",")]
        query = (
            query.join(AlertaClinica, PatientSnapshot.nss == AlertaClinica.nss)
            .filter(
                AlertaClinica.severidad.in_(severidades),
                AlertaClinica.atendida == False,
            )
            .distinct()
        )

    # Ordenamiento
    if order_by == "dias_sin_consulta":
        query = query.order_by(PatientSnapshot.dias_sin_consulta.desc())
    elif order_by == "ultima_actualizacion":
        query = query.order_by(PatientSnapshot.ultima_actualizacion.desc())
    else:  # n_alertas_rojas (default)
        query = query.order_by(
            func.coalesce(alertas_rojas_sq.c.n_alertas_rojas, 0).desc()
        )

    total = query.count()
    total_pages = max(1, (total + page_size - 1) // page_size)
    rows = query.offset((page - 1) * page_size).limit(page_size).all()

    items = [
        PatientSummary(
            nss=patient.nss,
            nombre_completo=patient.nombre_completo or "",
            cie10_principal=patient.cie10_principal,
            perfil_clinico=patient.perfil_clinico,
            dias_sin_consulta=patient.dias_sin_consulta,
            n_alertas_rojas=n_rojas,
            ultima_actualizacion=patient.ultima_actualizacion,
        )
        for patient, n_rojas in rows
    ]

    return PatientListResponse(items=items, total=total, page=page, total_pages=total_pages)




@router.get("/{nss}", response_model=PatientDetail)
def get_patient(nss: str, db: Session = Depends(get_db)):
    """Devuelve el estado clínico más reciente de un paciente por NSS."""
    patient = db.query(PatientSnapshot).filter(PatientSnapshot.nss == nss).first()
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Paciente con NSS {nss} no encontrado.",
        )
    return patient




@router.get("/{nss}/history", response_model=PatientHistoryResponse)
def get_patient_history(
    nss: str,
    desde: Optional[date] = Query(None, description="Fecha inicio (YYYY-MM-DD)"),
    hasta: Optional[date] = Query(None, description="Fecha fin (YYYY-MM-DD)"),
    db: Session = Depends(get_db),
):
    """Historial de alertas y narrativas generadas por el grafo para este paciente."""
    # Verificar que el paciente existe
    exists = db.query(PatientSnapshot.nss).filter(PatientSnapshot.nss == nss).first()
    if not exists:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Paciente con NSS {nss} no encontrado.",
        )

    alertas_q = db.query(AlertaClinica).filter(AlertaClinica.nss == nss)
    narrativas_q = db.query(NarrativaClinica).filter(NarrativaClinica.nss == nss)

    if desde:
        alertas_q = alertas_q.filter(AlertaClinica.fecha_generada >= desde)
        narrativas_q = narrativas_q.filter(NarrativaClinica.fecha_generada >= desde)
    if hasta:
        alertas_q = alertas_q.filter(AlertaClinica.fecha_generada <= hasta)
        narrativas_q = narrativas_q.filter(NarrativaClinica.fecha_generada <= hasta)

    alertas = alertas_q.order_by(AlertaClinica.fecha_generada.desc()).all()
    narrativas = narrativas_q.order_by(NarrativaClinica.fecha_generada.desc()).all()

    return PatientHistoryResponse(
        alertas_historico=[AlertaHistorico.model_validate(a) for a in alertas],
        narrativas_previas=[NarrativaHistorico.model_validate(n) for n in narrativas],
    )
