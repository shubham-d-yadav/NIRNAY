from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, timezone

from app.core.config import settings
from app.core.telemetry import logger
from app.db.database import init_db
from app.api.endpoints import health, voice, decision, ledger, incidents


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting NIRNAY Labs Engine...")
    await init_db()
    logger.info("Database schemas ready. Ready for incoming voice requests.")
    yield
    logger.info("Shutting down NIRNAY Labs Engine.")


app = FastAPI(
    title="NIRNAY — From Confusion to Clarity",
    description="Voice-first incident guidance and response assistant for India.",
    version="1.0.0",
    lifespan=lifespan
)

# Open CORS configuration for local Docker and dev server access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Root-level health endpoint (Mandated by Section 20: GET /health)
@app.get("/health", tags=["Health"])
def root_health():
    return {
        "status": "healthy",
        "service": "NIRNAY",
        "version": "1.0.0",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "database": "sqlite_ready",
        "safety_engine": "active"
    }


# Route Mounts
app.include_router(incidents.router, prefix="/api/v1/incidents")
app.include_router(health.router, prefix="/api/v1")
app.include_router(voice.router, prefix="/api/v1/voice")
app.include_router(decision.router, prefix="/api/v1/decision")
app.include_router(ledger.router, prefix="/api/v1/ledger")


@app.get("/")
def root():
    return {
        "product": "NIRNAY",
        "tagline": "From Confusion to Clarity",
        "health_check": "/health",
        "docs_url": "/docs"
    }
