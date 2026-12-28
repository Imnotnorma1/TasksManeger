# Внешние зависимости
from fastapi import APIRouter, HTTPException, status
# Внутренние модули
from ..config import cfg
from ..crud import sql_ping


router = APIRouter(
    tags=["Info"]
)


@router.get("/health")
async def health():
    try:
        if not await sql_ping():
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Database error"
            )

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database unavailable"
        )

    return {"status": "ok"}


@router.get("/api/info")
def info():
    return {"name": "Task Manager", "version": cfg.app_version}