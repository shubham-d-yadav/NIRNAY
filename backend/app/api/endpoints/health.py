from datetime import datetime, timezone

from fastapi import APIRouter

router = APIRouter()


@router.get("/health", tags=["Health"])
async def health_check():
    """Returns the operational status of NIRNAY Labs Engine."""
    return {
        "status": "healthy",
        "service": "NIRNAY Labs Autonomous Decision Engine",
        "version": "1.0.0",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "subsystems": {
            "decision_engine": "operational",
            "indic_speech_parser": "ready",
            "database": "sqlite_async_active"
        }
    }
