from pydantic import BaseModel, field_validator
from datetime import datetime
from uuid import UUID


class PayrollCreate(BaseModel):
    employee_id: UUID
    month: str
    base_salary: float
    deductions: float = 0.0

    @field_validator("base_salary")
    @classmethod
    def validate_base_salary(cls, value):
        if value < 0:
            raise ValueError("Base salary cannot be negative")
        return value

    @field_validator("deductions")
    @classmethod
    def validate_deductions(cls, value):
        if value < 0:
            raise ValueError("Deductions cannot be negative")
        return value


class PayrollRead(BaseModel):
    id: UUID
    employee_id: UUID
    month: str
    base_salary: float
    deductions: float
    net_salary: float
    generated_at: datetime