from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
import logging
from uuid import UUID

from app.database import get_session
from app.models import Payroll, Employee
from app.schemas import PayrollCreate, PayrollRead
from app.auth import require_roles
from app.services.email_services import send_email


logger = logging.getLogger("EMP_payroll-app")


router = APIRouter(
    prefix="/payroll",
    tags=["Payroll"],
)


@router.get(
    "/",
    response_model=list[PayrollRead],
    dependencies=[Depends(require_roles(["Admin", "HR"]))]
)
async def get_all_payrolls(
    session: AsyncSession = Depends(get_session)
):
    logger.info("Fetching all payroll records")

    payrolls = await Payroll.get_all(session)

    logger.info(f"Total payroll records fetched: {len(payrolls)}")

    return payrolls


@router.get(
    "/employee/{employee_id}/month/{month}",
    response_model=PayrollRead,
    dependencies=[Depends(require_roles(["Admin", "HR", "Employee"]))]
)
async def get_employee_month_payroll(
    employee_id: UUID,
    month: str,
    session: AsyncSession = Depends(get_session)
):
    logger.info(
        f"Fetching payroll for Employee ID: {employee_id}, Month: {month}"
    )

    payroll = await Payroll.get_employee_month(
        session,
        employee_id,
        month
    )

    if not payroll:
        logger.warning(
            f"Payroll not found for Employee ID: {employee_id}, Month: {month}"
        )
        raise HTTPException(
            status_code=404,
            detail="Payroll not found"
        )

    logger.info(
        f"Payroll found for Employee ID: {employee_id}, Month: {month}"
    )

    return payroll


@router.post(
    "/",
    response_model=PayrollRead,
    status_code=201,
    dependencies=[Depends(require_roles(["Admin"]))]
)
async def create_payroll(
    payroll_data: PayrollCreate,
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(get_session)
):
    logger.info(
        f"Creating payroll for Employee ID: {payroll_data.employee_id}, "
        f"Month: {payroll_data.month}"
    )

    try:
        payroll = await Payroll.create(session, payroll_data)

        employee = await session.get(Employee, payroll.employee_id)

        if employee and employee.email:
            subject = f"Payroll Generated for {payroll.month}"

            body = f"""
Hello {employee.name},

Your payroll has been generated.

Month: {payroll.month}
Base Salary: {payroll.base_salary}
Deductions: {payroll.deductions}
Net Salary: {payroll.net_salary}

Generated At: {payroll.generated_at}

Thank you,
Employee Payroll Management System
"""

            background_tasks.add_task(
                send_email,
                employee.email,
                subject,
                body
            )

        logger.info(
            f"Payroll created successfully ID: {payroll.id} "
            f"for Employee ID: {payroll.employee_id}"
        )

        return payroll

    except ValueError as e:
        logger.warning(f"Payroll validation error: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except Exception as e:
        logger.error(f"Unexpected error while creating payroll: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Internal server error while creating payroll"
        )