from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import logging

from app.database import get_session
from app.models import Employee, AuditLog
from app.auth import verify_password, create_access_token, get_current_employee
from app.schemas import EmployeeRead
from app.schemas.auth import LoginResponse


logger = logging.getLogger("EMP_payroll-app")

router = APIRouter(
    prefix="/auth",
    tags=["Auth"]
)


@router.get("/me", response_model=EmployeeRead)
async def get_me(
    current_employee: Employee = Depends(get_current_employee)
):
    return current_employee


@router.post("/login", response_model=LoginResponse)
async def login(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    session: AsyncSession = Depends(get_session)
):
    logger.info(f"Login attempt for email: {form_data.username}")

    statement = select(Employee).where(Employee.email == form_data.username)
    result = await session.execute(statement)
    employee = result.scalar_one_or_none()

    client_ip = request.client.host if request.client else None

    if not employee:
        await AuditLog.create_log(
            session=session,
            authorized_user=form_data.username,
            security_event="Failed Login - Email Not Found",
            access_point="/auth/login",
            ip_address=client_ip,
            status="Failed"
        )

        logger.warning(f"Login failed: email not found - {form_data.username}")

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    try:
        password_valid = verify_password(
            form_data.password,
            employee.hashed_password
        )

    except Exception as e:
        await AuditLog.create_log(
            session=session,
            authorized_user=employee.email,
            security_event="Password Verification Error",
            access_point="/auth/login",
            ip_address=client_ip,
            status="Failed"
        )

        logger.error(
            f"Password verification error for employee ID {employee.id}: {str(e)}"
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Password verification failed"
        )

    if not password_valid:
        await AuditLog.create_log(
            session=session,
            authorized_user=employee.email,
            security_event="Failed Login - Wrong Password",
            access_point="/auth/login",
            ip_address=client_ip,
            status="Failed"
        )

        logger.warning(
            f"Login failed: wrong password for employee ID {employee.id}"
        )

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    access_token = create_access_token(
        data={
            "sub": str(employee.id),
            "role": employee.role
        }
    )

    await AuditLog.create_log(
        session=session,
        authorized_user=employee.email,
        security_event="Login Successful",
        access_point="/auth/login",
        ip_address=client_ip,
        status="Success"
    )

    logger.info(f"Login successful for employee ID {employee.id}")

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }