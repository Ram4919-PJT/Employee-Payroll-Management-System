from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
import logging

from app.database import get_session
from app.models import AuditLog
from app.schemas import AuditLogRead
from app.auth import require_roles


logger = logging.getLogger("EMP_payroll-app")


router = APIRouter(
    prefix="/audit-logs",
    tags=["Audit Logs"]
)


@router.get(
    "/",
    response_model=list[AuditLogRead],
    dependencies=[Depends(require_roles(["Admin"]))]
)
async def get_all_audit_logs(
    session: AsyncSession = Depends(get_session)
):
    logger.info("Fetching all audit logs")

    logs = await AuditLog.get_all(session)

    logger.info(f"Total audit logs fetched: {len(logs)}")

    return logs


@router.get(
    "/recent",
    response_model=list[AuditLogRead],
    dependencies=[Depends(require_roles(["Admin"]))]
)
async def get_recent_audit_logs(
    limit: int = 10,
    session: AsyncSession = Depends(get_session)
):
    logger.info(f"Fetching recent audit logs, limit: {limit}")

    logs = await AuditLog.get_recent(session, limit)

    logger.info(f"Recent audit logs fetched: {len(logs)}")

    return logs