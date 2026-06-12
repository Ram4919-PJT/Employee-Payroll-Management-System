from fastapi import Depends, HTTPException, APIRouter, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
import logging
from uuid import UUID

from app.database import get_session
from app.models import LeaveApplication, Employee
from app.schemas import (
    LeaveCreate,
    LeaveUpdate,
    LeaveRead,
    CreateResponse,
    MessageResponse,
)
from app.auth import require_roles
from app.services.email_services import send_email


logger = logging.getLogger("EMP_payroll-app")


router = APIRouter(
    prefix="/leaveapplication",
    tags=["LeaveApplication"],
)


@router.get(
    "/",
    response_model=list[LeaveRead],
    dependencies=[Depends(require_roles(["Admin", "HR"]))]
)
async def leave_read(
    session: AsyncSession = Depends(get_session)
):
    logger.info("Fetching all leave applications")

    leaves = await LeaveApplication.get_all(session)

    logger.info(f"Total leave records fetched: {len(leaves)}")

    return leaves


@router.get(
    "/{leave_id}",
    response_model=LeaveRead,
    dependencies=[Depends(require_roles(["Admin", "HR", "Employee"]))]
)
async def leave_read_one(
    leave_id: UUID,
    session: AsyncSession = Depends(get_session)
):
    logger.info(f"Fetching leave ID: {leave_id}")

    record = await LeaveApplication.get_by_id(session, leave_id)

    if not record:
        logger.warning(f"Leave not found ID: {leave_id}")
        raise HTTPException(
            status_code=404,
            detail="Leave not found"
        )

    logger.info(f"Leave record found ID: {leave_id}")

    return record


@router.post(
    "/",
    response_model=CreateResponse,
    status_code=201,
    dependencies=[Depends(require_roles(["Admin", "HR", "Employee"]))]
)
async def leave_create(
    create_leave: LeaveCreate,
    session: AsyncSession = Depends(get_session)
):
    logger.info("Creating new leave application")

    try:
        leave_instance = await LeaveApplication.create(session, create_leave)

        logger.info(f"Leave created successfully ID: {leave_instance.id}")

        return {
            "message": "Leave created successfully",
            "id": leave_instance.id
        }

    except Exception as e:
        logger.error(f"Error creating leave: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )


@router.put(
    "/{leave_id}",
    response_model=LeaveRead,
    dependencies=[Depends(require_roles(["Admin", "HR"]))]
)
async def leave_update(
    leave_id: UUID,
    leave_update: LeaveUpdate,
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(get_session)
):
    logger.info(f"Updating leave ID: {leave_id}")

    record = await LeaveApplication.get_by_id(session, leave_id)

    if not record:
        logger.warning(f"Leave not found for update ID: {leave_id}")
        raise HTTPException(
            status_code=404,
            detail="Leave not found"
        )

    try:
        updated_record = await record.update_record(session, leave_update)

        employee = await session.get(Employee, updated_record.employee_id)

        if employee and employee.email:
            subject = "Leave Application Status Updated"

            body = f"""
Hello {employee.name},

Your leave application has been updated.

Leave Dates: {updated_record.start_date} to {updated_record.end_date}
Status: {updated_record.status}

Reason:
{updated_record.reason}

Thank you,
Employee Payroll Management System
"""

            background_tasks.add_task(
                send_email,
                employee.email,
                subject,
                body
            )

        logger.info(f"Leave updated successfully ID: {leave_id}")

        return updated_record

    except Exception as e:
        logger.error(f"Error updating leave ID {leave_id}: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )


@router.delete(
    "/{leave_id}",
    response_model=MessageResponse,
    dependencies=[Depends(require_roles(["Admin", "HR"]))]
)
async def leave_delete(
    leave_id: UUID,
    session: AsyncSession = Depends(get_session)
):
    logger.info(f"Deleting leave ID: {leave_id}")

    record = await LeaveApplication.get_by_id(session, leave_id)

    if not record:
        logger.warning(f"Leave not found for delete ID: {leave_id}")
        raise HTTPException(
            status_code=404,
            detail="Leave not found"
        )

    try:
        await record.delete_record(session)

        logger.info(f"Leave deleted successfully ID: {leave_id}")

        return {
            "message": "Leave deleted successfully"
        }

    except Exception as e:
        logger.error(f"Error deleting leave ID {leave_id}: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )