from fastapi import APIRouter
from sqlalchemy import text

from app.deps import DBSession

router = APIRouter(tags=["health"])

@router.get("/health")
async def health_check(db: DBSession) -> dict[str, str]:
    now = db.execute(text("SELECT now()")).scalar()
    return {"status": "ok", "timestamp": str(now)}