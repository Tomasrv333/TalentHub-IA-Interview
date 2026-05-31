from datetime import UTC, datetime

from fastapi import APIRouter

router = APIRouter(prefix="/api/v1/health", tags=["Health"])


@router.get("", summary="Liveness probe")
async def health_check() -> dict:
    return {"status": "healthy", "timestamp": datetime.now(UTC).isoformat()}
