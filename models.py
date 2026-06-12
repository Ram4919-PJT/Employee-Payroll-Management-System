from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from datetime import date, datetime
from typing import Optional, List
from pydantic import field_validator
from uuid import UUID, uuid4

from app.auth import hash_password


class Department(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)

    name: str
    description: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    employees: List["Employee"] = Relationship(back_populates="department")

    @classmethod
    async def get_all(cls, session: AsyncSession):
        result = await session.execute(select(cls))
        return result.scalars().all()

    @classmethod
    async def get_by_id(cls, session: AsyncSession, department_id: UUID):
        return await session.get(cls, department_id)

    @classmethod
    async def create(cls, session: AsyncSession, data):
        try:
            instance = cls(**data.model_dump())
            session.add(instance)
            await session.commit()
            await session.refresh(instance)
            return instance
        except Exception:
            await session.rollback()
            raise

    async def update_record(self, session: AsyncSession, data):
        try:
            update_data = data.model_dump(exclude_unset=True)

            for key, value in update_data.items():
                setattr(self, key, value)

            await session.commit()
            await session.refresh(self)
            return self

        except Exception:
            await session.rollback()
            raise

    async def delete_record(self, session: AsyncSession):
        try:
            await session.delete(self)
            await session.commit()

        except Exception:
            await session.rollback()
            raise


class Employee(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)

    name: str
    email: str = Field(index=True, unique=True)

    department_id: Optional[UUID] = Field(
        default=None,
        foreign_key="department.id"
    )

    designation: Optional[str] = None
    date_of_joining: Optional[date] = None
    salary: float = 0.0
    status: str = "Active"
    role: str = "Employee"
    hashed_password: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

    department: Optional[Department] = Relationship(back_populates="employees")
    attendances: List["Attendance"] = Relationship(back_populates="employee")
    leaves: List["LeaveApplication"] = Relationship(back_populates="employee")
    payrolls: List["Payroll"] = Relationship(back_populates="employee")

    @classmethod
    async def get_all(cls, session: AsyncSession):
        result = await session.execute(select(cls))
        return result.scalars().all()

    @classmethod
    async def get_by_id(cls, session: AsyncSession, emp_id: UUID):
        return await session.get(cls, emp_id)

    @classmethod
    async def create(cls, session: AsyncSession, employee_data):
        try:
            result = await session.execute(
                select(cls).where(cls.email == employee_data.email)
            )
            existing_employee = result.scalar_one_or_none()

            if existing_employee:
                raise ValueError("Email already exists")

            employee_dict = employee_data.model_dump()
            plain_password = employee_dict.pop("password", None)

            if not plain_password:
                raise ValueError("Password is required")

            employee = cls(
                **employee_dict,
                hashed_password=hash_password(plain_password)
            )

            session.add(employee)
            await session.commit()
            await session.refresh(employee)

            return employee

        except Exception:
            await session.rollback()
            raise

    async def update_record(self, session: AsyncSession, data):
        try:
            update_data = data.model_dump(exclude_unset=True)

            for key, value in update_data.items():
                setattr(self, key, value)

            await session.commit()
            await session.refresh(self)
            return self

        except Exception:
            await session.rollback()
            raise

    async def delete_record(self, session: AsyncSession):
        try:
            await session.delete(self)
            await session.commit()

        except Exception:
            await session.rollback()
            raise


class Attendance(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)

    employee_id: UUID = Field(foreign_key="employee.id")

    check_in: datetime
    check_out: Optional[datetime] = None
    note: Optional[str] = None

    employee: Optional[Employee] = Relationship(back_populates="attendances")

    @classmethod
    async def get_all(cls, session: AsyncSession):
        result = await session.execute(select(cls))
        return result.scalars().all()

    @classmethod
    async def get_by_id(cls, session: AsyncSession, attendance_id: UUID):
        return await session.get(cls, attendance_id)

    @classmethod
    async def create(cls, session: AsyncSession, data):
        try:
            instance = cls(**data.model_dump())
            session.add(instance)
            await session.commit()
            await session.refresh(instance)
            return instance

        except Exception:
            await session.rollback()
            raise

    async def update_record(self, session: AsyncSession, data):
        try:
            update_data = data.model_dump(exclude_unset=True)

            for key, value in update_data.items():
                setattr(self, key, value)

            await session.commit()
            await session.refresh(self)
            return self

        except Exception:
            await session.rollback()
            raise

    async def delete_record(self, session: AsyncSession):
        try:
            await session.delete(self)
            await session.commit()

        except Exception:
            await session.rollback()
            raise


class LeaveApplication(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)

    employee_id: UUID = Field(foreign_key="employee.id")

    start_date: date
    end_date: date
    reason: Optional[str] = None
    status: str = "pending"
    applied_at: datetime = Field(default_factory=datetime.utcnow)
    reviewed_at: Optional[datetime] = None

    employee: Optional[Employee] = Relationship(back_populates="leaves")

    @classmethod
    async def get_all(cls, session: AsyncSession):
        result = await session.execute(select(cls))
        return result.scalars().all()

    @classmethod
    async def get_by_id(cls, session: AsyncSession, leave_id: UUID):
        return await session.get(cls, leave_id)

    @classmethod
    async def create(cls, session: AsyncSession, data):
        try:
            instance = cls(**data.model_dump())
            session.add(instance)
            await session.commit()
            await session.refresh(instance)
            return instance

        except Exception:
            await session.rollback()
            raise

    async def update_record(self, session: AsyncSession, data):
        try:
            update_data = data.model_dump(exclude_unset=True)

            for key, value in update_data.items():
                setattr(self, key, value)

            await session.commit()
            await session.refresh(self)
            return self

        except Exception:
            await session.rollback()
            raise

    async def delete_record(self, session: AsyncSession):
        try:
            await session.delete(self)
            await session.commit()

        except Exception:
            await session.rollback()
            raise


class Payroll(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)

    employee_id: UUID = Field(foreign_key="employee.id")

    month: str
    base_salary: float
    deductions: float = 0.0
    net_salary: float
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    employee: Optional[Employee] = Relationship(back_populates="payrolls")

    @field_validator("net_salary")
    @classmethod
    def validate_net_salary(cls, value, info):
        base = info.data.get("base_salary", 0)
        deductions = info.data.get("deductions", 0)

        if value != base - deductions:
            raise ValueError("Net salary must be base_salary - deductions")

        return value

    @classmethod
    async def get_all(cls, session: AsyncSession):
        result = await session.execute(select(cls))
        return result.scalars().all()

    @classmethod
    async def get_employee_month(
        cls,
        session: AsyncSession,
        employee_id: UUID,
        month: str
    ):
        statement = select(cls).where(
            cls.employee_id == employee_id,
            cls.month == month
        )

        result = await session.execute(statement)
        return result.scalar_one_or_none()

    @classmethod
    async def create(cls, session: AsyncSession, data):
        try:
            employee = await session.get(Employee, data.employee_id)

            if not employee:
                raise ValueError("Employee not found")

            net_salary = data.base_salary - data.deductions

            instance = cls(
                employee_id=data.employee_id,
                month=data.month,
                base_salary=data.base_salary,
                deductions=data.deductions,
                net_salary=net_salary
            )

            session.add(instance)
            await session.commit()
            await session.refresh(instance)

            return instance

        except IntegrityError:
            await session.rollback()
            raise ValueError("Payroll integrity error")

        except Exception:
            await session.rollback()
            raise

    async def delete_record(self, session: AsyncSession):
        try:
            await session.delete(self)
            await session.commit()

        except Exception:
            await session.rollback()
            raise


class AuditLog(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)

    authorized_user: str
    security_event: str
    access_point: str

    ip_address: Optional[str] = None
    status: str = "Success"

    timestamp: datetime = Field(default_factory=datetime.utcnow)

    @classmethod
    async def create_log(
        cls,
        session: AsyncSession,
        authorized_user: str,
        security_event: str,
        access_point: str,
        ip_address: Optional[str] = None,
        status: str = "Success"
    ):
        audit_log = cls(
            authorized_user=authorized_user,
            security_event=security_event,
            access_point=access_point,
            ip_address=ip_address,
            status=status
        )

        session.add(audit_log)
        await session.commit()
        await session.refresh(audit_log)

        return audit_log

    @classmethod
    async def get_recent(cls, session: AsyncSession, limit: int = 10):
        statement = (
            select(cls)
            .order_by(cls.timestamp.desc())
            .limit(limit)
        )

        result = await session.execute(statement)
        return result.scalars().all()

    @classmethod
    async def get_all(cls, session: AsyncSession):
        statement = select(cls).order_by(cls.timestamp.desc())

        result = await session.execute(statement)
        return result.scalars().all()