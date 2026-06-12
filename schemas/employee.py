from pydantic import BaseModel,field_validator,EmailStr
from datetime import datetime,date
from uuid import UUID

class EmployeeCreate(BaseModel):
    name: str
    email: EmailStr
    department_id: UUID | None = None
    designation: str | None = None
    date_of_joining: date | None = None
    salary: float
    status: str = "Active"
    password: str
    role: str = "Employee"

    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        if not value.strip():
            raise ValueError("Employee name cannot be empty")
        if len(value) < 3:
            raise ValueError("Employee name must be at least 3 characters")
        return value

    @field_validator("email")
    @classmethod
    def validate_email(cls, value):
        if not str(value).endswith("@gmail.com"):
            raise ValueError("Only Gmail addresses allowed")
        return value

    @field_validator("salary")
    @classmethod
    def validate_salary(cls, value):
        if value < 0:
            raise ValueError("Salary cannot be negative")
        return value

    @field_validator("status")
    @classmethod
    def validate_status(cls, value):
        allowed = ["Active", "Inactive", "Resigned", "Terminated"]

        if value not in allowed:
            raise ValueError(f"Status must be one of {allowed}")

        return value

    @field_validator("role")
    @classmethod
    def validate_role(cls, value):
        allowed = ["Admin", "HR", "Employee"]

        if value not in allowed:
            raise ValueError(f"Role must be one of {allowed}")

        return value

class EmployeeUpdate(BaseModel):
    name: str | None = None
    email: EmailStr | None = None
    department_id: UUID | None = None
    designation: str | None = None
    date_of_joining: date | None = None
    salary: float | None = None
    status: str | None = None
    role: str | None = None

    @field_validator("role")
    @classmethod
    def validate_role(cls, value):
        if value is None:
            return value

        allowed = ["Admin", "HR", "Employee"]

        if value not in allowed:
            raise ValueError(f"Role must be one of {allowed}")

        return value


class EmployeeRead(BaseModel):
    id: UUID
    name: str
    email: str
    department_id: UUID | None = None
    designation: str | None = None
    date_of_joining: date | None = None
    salary: float
    status: str
    role: str
    created_at: datetime