from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
import logging

from app.database import get_session
from app.models import Employee, Payroll, LeaveApplication
from app.schemas import AdminSummaryResponse, RoleDistributionResponse
from app.auth import require_roles


logger = logging.getLogger("EMP_payroll-app")


router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)


@router.get(
    "/admin-summary",
    response_model=AdminSummaryResponse,
    dependencies=[Depends(require_roles(["Admin"]))]
)
async def get_admin_summary(
    session: AsyncSession = Depends(get_session)
):
    logger.info("Fetching admin dashboard summary")

    total_payroll_result = await session.execute(
        select(func.coalesce(func.sum(Payroll.net_salary), 0))
    )
    total_payroll = total_payroll_result.scalar_one()

    active_employees_result = await session.execute(
        select(func.count(Employee.id)).where(Employee.status == "Active")
    )
    active_employees = active_employees_result.scalar_one()

    pending_actions_result = await session.execute(
        select(func.count(LeaveApplication.id)).where(
            LeaveApplication.status == "pending"
        )
    )
    pending_actions = pending_actions_result.scalar_one()

    return {
        "total_payroll": float(total_payroll),
        "active_employees": active_employees,
        "pending_actions": pending_actions,
        "system_uptime": "99.98%"
    }


@router.get(
    "/role-distribution",
    response_model=RoleDistributionResponse,
    dependencies=[Depends(require_roles(["Admin"]))]
)
async def get_role_distribution(
    session: AsyncSession = Depends(get_session)
):
    logger.info("Fetching role distribution")

    total_result = await session.execute(
        select(func.count(Employee.id)).where(Employee.status == "Active")
    )
    total_active = total_result.scalar_one()

    role_result = await session.execute(
        select(Employee.role, func.count(Employee.id))
        .where(Employee.status == "Active")
        .group_by(Employee.role)
    )

    rows = role_result.all()

    roles = []

    for role, count in rows:
        percentage = 0

        if total_active > 0:
            percentage = round((count / total_active) * 100, 2)

        roles.append(
            {
                "role": role,
                "count": count,
                "percentage": percentage
            }
        )

    return {
        "total_active": total_active,
        "roles": roles
    }