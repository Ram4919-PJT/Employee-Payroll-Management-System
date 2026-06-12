from fastapi import Depends, HTTPException, APIRouter
from sqlalchemy.ext.asyncio import AsyncSession
import logging
from uuid import UUID

from app.database import get_session
from app.models import Employee
from app.schemas import (
    EmployeeCreate,
    EmployeeUpdate,
    EmployeeRead,
    CreateResponse,
    MessageResponse,
)
from app.auth import require_roles


logger = logging.getLogger("EMP_payroll-app")


router = APIRouter(
    prefix="/employee",
    tags=["Employee"],
)


@router.get(
    "/",
    response_model=list[EmployeeRead],
    dependencies=[Depends(require_roles(["Admin", "HR"]))]
)
async def employee_read(
    session: AsyncSession = Depends(get_session)
):
    logger.info("Fetching all employees")

    employees = await Employee.get_all(session)

    logger.info(f"Total employees fetched: {len(employees)}")

    return employees


@router.get(
    "/{employee_id}",
    response_model=EmployeeRead,
    dependencies=[Depends(require_roles(["Admin", "HR", "Employee"]))]
)
async def employee_read_one(
    employee_id: UUID,
    session: AsyncSession = Depends(get_session)
):
    logger.info(f"Fetching employee ID: {employee_id}")

    record = await Employee.get_by_id(session, employee_id)

    if not record:
        logger.warning(f"Employee not found ID: {employee_id}")
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    logger.info(f"Employee found ID: {employee_id}")

    return record


@router.post(
    "/",
    response_model=CreateResponse,
    status_code=201,
    dependencies=[Depends(require_roles(["Admin", "HR"]))]
)
async def employee_create(
    create_employee: EmployeeCreate,
    session: AsyncSession = Depends(get_session)
):
    logger.info(f"Creating new employee with email: {create_employee.email}")

    try:
        emp_instance = await Employee.create(session, create_employee)

        logger.info(f"Employee created successfully ID: {emp_instance.id}")

        return {
            "message": "Employee created successfully",
            "id": emp_instance.id
        }

    except ValueError as e:
        logger.warning(f"Employee creation failed: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except Exception as e:
        logger.error(f"Unexpected error creating employee: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Internal server error while creating employee"
        )


@router.put(
    "/{emp_id}",
    response_model=EmployeeRead,
    dependencies=[Depends(require_roles(["Admin", "HR"]))]
)
async def employee_update(
    emp_id: int,
    emp_update: EmployeeUpdate,
    session: AsyncSession = Depends(get_session)
):
    logger.info(f"Updating employee ID: {emp_id}")

    record = await Employee.get_by_id(session, emp_id)

    if not record:
        logger.warning(f"Employee not found for update ID: {emp_id}")
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    try:
        updated_record = await record.update_record(session, emp_update)

        logger.info(f"Employee updated successfully ID: {emp_id}")

        return updated_record

    except Exception as e:
        logger.error(f"Error updating employee ID {emp_id}: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )


@router.delete(
    "/{emp_id}",
    response_model=MessageResponse,
    dependencies=[Depends(require_roles(["Admin"]))]
)
async def employee_delete(
    emp_id: UUID,
    session: AsyncSession = Depends(get_session)
):
    logger.info(f"Deleting employee ID: {emp_id}")

    record = await Employee.get_by_id(session, emp_id)

    if not record:
        logger.warning(f"Employee not found for delete ID: {emp_id}")
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    try:
        await record.delete_record(session)

        logger.info(f"Employee deleted successfully ID: {emp_id}")

        return {
            "message": "Employee deleted successfully"
        }

    except Exception as e:
        logger.error(f"Error deleting employee ID {emp_id}: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )