from fastapi import Depends, HTTPException, APIRouter
from sqlalchemy.ext.asyncio import AsyncSession
import logging
from uuid import UUID

from app.database import get_session
from app.models import Attendance
from app.schemas import (AttendanceCreate,AttendanceUpdate,AttendanceRead,MessageResponse)
from app.auth import require_roles


logger = logging.getLogger("EMP_payroll-app")


router = APIRouter(
    prefix="/attendance",
    tags=["Attendance"],
)


@router.get(
    "/",
    response_model=list[AttendanceRead],
    dependencies=[Depends(require_roles(["Admin", "HR"]))]
)
async def get_all_attendance(
    session: AsyncSession = Depends(get_session)
):
    logger.info("Fetching all attendance records")

    records = await Attendance.get_all(session)

    logger.info(f"Total attendance records fetched: {len(records)}")

    return records


@router.get(
    "/{attendance_id}",
    response_model=AttendanceRead,
    dependencies=[Depends(require_roles(["Admin", "HR", "Employee"]))]
)
async def get_attendance(
    attendance_id: UUID,
    session: AsyncSession = Depends(get_session)
):
    logger.info(f"Fetching attendance record ID: {attendance_id}")

    record = await Attendance.get_by_id(session, attendance_id)

    if not record:
        logger.warning(f"Attendance not found with ID: {attendance_id}")
        raise HTTPException(
            status_code=404,
            detail="Attendance not found"
        )

    logger.info(f"Attendance record found ID: {attendance_id}")

    return record


@router.post(
    "/",
    response_model=AttendanceRead,
    status_code=201,
    dependencies=[Depends(require_roles(["Admin", "HR"]))]
)
async def create_attendance(
    create_attendance: AttendanceCreate,
    session: AsyncSession = Depends(get_session)
):
    logger.info("Creating new attendance record")

    try:
        record = await Attendance.create(session, create_attendance)

        logger.info(f"Attendance record created successfully ID: {record.id}")

        return record

    except Exception as e:
        logger.error(f"Error creating attendance: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )


@router.put(
    "/{attendance_id}",
    response_model=AttendanceRead,
    dependencies=[Depends(require_roles(["Admin", "HR"]))]
)
async def update_attendance(
    attendance_id: UUID,
    att_update: AttendanceUpdate,
    session: AsyncSession = Depends(get_session)
):
    logger.info(f"Updating attendance ID: {attendance_id}")

    record = await Attendance.get_by_id(session, attendance_id)

    if not record:
        logger.warning(f"Attendance not found for update ID: {attendance_id}")
        raise HTTPException(
            status_code=404,
            detail="Attendance not found"
        )

    try:
        updated_record = await record.update_record(session, att_update)

        logger.info(f"Attendance updated successfully ID: {attendance_id}")

        return updated_record

    except Exception as e:
        logger.error(f"Error updating attendance ID {attendance_id}: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )


@router.delete(
    "/{attendance_id}",
    response_model=MessageResponse,
    dependencies=[Depends(require_roles(["Admin"]))]
)
async def delete_attendance(
    attendance_id: UUID,
    session: AsyncSession = Depends(get_session)
):
    logger.info(f"Deleting attendance ID: {attendance_id}")

    record = await Attendance.get_by_id(session, attendance_id)

    if not record:
        logger.warning(f"Attendance not found for delete ID: {attendance_id}")
        raise HTTPException(
            status_code=404,
            detail="Attendance not found"
        )

    try:
        await record.delete_record(session)

        logger.info(f"Attendance deleted successfully ID: {attendance_id}")

        return {
            "message": "Attendance deleted successfully"
        }

    except Exception as e:
        logger.error(f"Error deleting attendance ID {attendance_id}: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )