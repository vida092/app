import time

from fastapi import APIRouter
from sqlalchemy import text

from app.db.session import engine

router = APIRouter()


def _check_db() -> dict:
    start = time.monotonic()
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        latency_ms = round((time.monotonic() - start) * 1000)
        return {"status": "healthy", "latency_ms": latency_ms}
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}


def _check_redis() -> dict:
    try:
        import redis as redis_lib
        from app.core.config import settings  # type: ignore

        start = time.monotonic()
        r = redis_lib.from_url(getattr(settings, "REDIS_URL", "redis://localhost:6379"))
        r.ping()
        latency_ms = round((time.monotonic() - start) * 1000)
        return {"status": "healthy", "latency_ms": latency_ms}
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}


def _check_ollama() -> dict:
    try:
        import httpx
        from app.core.config import settings  # type: ignore

        url = getattr(settings, "OLLAMA_URL", "http://localhost:11434")
        start = time.monotonic()
        resp = httpx.get(f"{url}/api/tags", timeout=3.0)
        latency_ms = round((time.monotonic() - start) * 1000)
        if resp.status_code == 200:
            return {"status": "healthy", "model": "llama3.1:8b", "latency_ms": latency_ms}
        return {"status": "unhealthy", "error": f"HTTP {resp.status_code}"}
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}


@router.get("/health")
def health_check():
    """Verifica el estado de SQLite, Redis y Ollama."""
    db_status = _check_db()
    redis_status = _check_redis()
    ollama_status = _check_ollama()

    healthy_services = sum(
        1 for s in [db_status, redis_status, ollama_status] if s["status"] == "healthy"
    )

    if healthy_services == 3:
        overall = "healthy"
    elif db_status["status"] == "unhealthy":
        overall = "unhealthy"
    else:
        overall = "degraded"  # BD ok pero Redis u Ollama caídos

    return {
        "status": overall,
        "postgresql": db_status,   # SQLite en PoC
        "redis": redis_status,
        "ollama": ollama_status,
    }
