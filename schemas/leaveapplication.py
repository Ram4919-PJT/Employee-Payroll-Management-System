from pydantic import BaseModel, field_validator
from datetime import datetime, date
from uuid import UUID


class LeaveCreate(BaseModel):
    employee_id: UUID
    start_date: date
    end_date: date
    reason: str | None = None

    @field_validator("end_date")
    @classmethod
    def validate_leave_dates(cls, value, info):
        start_date = info.data.get("start_date")
        if start_date and value < start_date:
            raise ValueError("End date cannot be before start date")
        return value


class LeaveUpdate(BaseModel):
    status: str | None = None
    reviewed_at: datetime | None = None

    @field_validator("status")
    @classmethod
    def validate_status(cls, value):
        if value is None:
            return value

        allowed = ["pending", "approved", "rejected"]

        if value not in allowed:
            raise ValueError(f"Status must be one of {allowed}")

        return value


class LeaveRead(BaseModel):
    id: UUID
    employee_id: UUID
    start_date: date
    end_date: date
    reason: str | None = None
    status: str
    applied_at: datetime
    reviewed_at: datetime | None = None