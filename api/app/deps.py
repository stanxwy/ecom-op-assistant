# app/api/deps.py  —— FastAPI 依赖层，集中所有 Annotated 别名
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.db.session import get_db

SessionDep = Annotated[Session, Depends(get_db)]
# 以后 Redis、分页、租户等依赖都往这里放