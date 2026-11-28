from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.telemetry import logger
from app.db.database import init_db
from app.api.endpoints import health, voice, decision, ledger


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize Database Schemas
    logger.info("Initializing NIRNAY Labs Engine...")
    await init_db()
    logger.info("Database schemas verified.")
    yield
    # Shutdown
    logger.info("Shutting down NIRNAY Labs Engine.")


app = FastAPI(
    title="NIRNAY Labs - Voice-First Decision Engine",
    description="Autonomous Decision & Transaction Engine for Indic Speech & Bharat Commerce",
    version="1.0.0",
    lifespan=lifespan
)

# Enterprise CORS Policy
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Route Mounts
app.include_router(health.router, prefix="/api/v1")
app.include_router(voice.router, prefix="/api/v1/voice")
app.include_router(decision.router, prefix="/api/v1/decision")
app.include_router(ledger.router, prefix="/api/v1/ledger")


@app.get("/")
def root():
    return {
        "engine": "NIRNAY Labs",
        "docs_url": "/docs",
        "status": "RUNNING"
    }
