from fastapi import FastAPI
from app.db.session import engine, Base
from app.db.models import PatientSnapshot, AlertaClinica, NarrativaClinica  # noqa: F401 — registra tablas
from app.api.v1.endpoints import patients, alerts, system

# Crea todas las tablas si no existen
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Analyt-IA API",
    version="1.0.0",
    description="Sistema Multiagente de Vigilancia Clínica Continua — IMSS PoC",
)

app.include_router(patients.router, prefix="/api/v1/patients", tags=["Pacientes"])
app.include_router(alerts.router,   prefix="/api/v1/alerts",   tags=["Alertas"])
app.include_router(system.router,   prefix="/api/v1",          tags=["Sistema"])
