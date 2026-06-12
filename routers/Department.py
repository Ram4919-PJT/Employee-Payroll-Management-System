from fastapi import Depends, HTTPException, APIRouter
from sqlalchemy.ext.asyncio import AsyncSession
import logging
from uuid import UUID

from app.database import get_session
from app.models import Department
from app.schemas import (
    DepartmentCreate,
    DepartmentUpdate,
    DepartmentRead,
    MessageResponse,
)
from app.auth import require_roles


logger = logging.getLogger("EMP_payroll-app")


router = APIRouter(
    prefix="/department",
    tags=["Department"]
)


@router.get(
    "/",
    response_model=list[DepartmentRead],
    dependencies=[Depends(require_roles(["Admin", "HR", "Employee"]))]
)
async def get_departments(
    session: AsyncSession = Depends(get_session)
):
    logger.info("Fetching all departments")

    departments = await Department.get_all(session)

    logger.info(f"Total departments fetched: {len(departments)}")

    return departments


@router.get(
    "/{department_id}",
    response_model=DepartmentRead,
    dependencies=[Depends(require_roles(["Admin", "HR", "Employee"]))]
)
async def get_department(
    department_id: UUID,
    session: AsyncSession = Depends(get_session)
):
    logger.info(f"Fetching department ID: {department_id}")

    record = await Department.get_by_id(session, department_id)

    if not record:
        logger.warning(f"Department not found ID: {department_id}")
        raise HTTPException(
            status_code=404,
            detail="Department not found"
        )

    logger.info(f"Department found ID: {department_id}")

    return record


@router.post(
    "/",
    response_model=DepartmentRead,
    status_code=201,
    dependencies=[Depends(require_roles(["Admin"]))]
)
async def create_department(
    create_data: DepartmentCreate,
    session: AsyncSession = Depends(get_session)
):
    logger.info("Creating new department")

    try:
        department = await Department.create(session, create_data)

        logger.info(f"Department created successfully ID: {department.id}")

        return department

    except Exception as e:
        logger.error(f"Error creating department: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )


@router.put(
    "/{department_id}",
    response_model=DepartmentRead,
    dependencies=[Depends(require_roles(["Admin"]))]
)
async def update_department(
    department_id: UUID,
    dep_update: DepartmentUpdate,
    session: AsyncSession = Depends(get_session)
):
    logger.info(f"Updating department ID: {department_id}")

    record = await Department.get_by_id(session, department_id)

    if not record:
        logger.warning(f"Department not found for update ID: {department_id}")
        raise HTTPException(
            status_code=404,
            detail="Department not found"
        )

    try:
        updated_record = await record.update_record(session, dep_update)

        logger.info(f"Department updated successfully ID: {department_id}")

        return updated_record

    except Exception as e:
        logger.error(f"Error updating department ID {department_id}: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )


@router.delete(
    "/{department_id}",
    response_model=MessageResponse,
    dependencies=[Depends(require_roles(["Admin"]))]
)
async def delete_department(
    department_id: UUID,
    session: AsyncSession = Depends(get_session)
):
    logger.info(f"Deleting department ID: {department_id}")

    record = await Department.get_by_id(session, department_id)

    if not record:
        logger.warning(f"Department not found for delete ID: {department_id}")
        raise HTTPException(
            status_code=404,
            detail="Department not found"
        )

    try:
        await record.delete_record(session)

        logger.info(f"Department deleted successfully ID: {department_id}")

        return {
            "message": "Department deleted successfully"
        }

    except Exception as e:
        logger.error(f"Error deleting department ID {department_id}: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )