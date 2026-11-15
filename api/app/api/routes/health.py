from fastapi import APIRouter
from sqlalchemy import text

from app.deps import SessionDep

router = APIRouter(tags=["health"])

@router.get("/health")
async def health_check(db: SessionDep) -> dict[str, str]:
    now = db.execute(text("SELECT now()")).scalar()
    return {"status": "ok", "timestamp": str(now)}