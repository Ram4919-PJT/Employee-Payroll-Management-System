from pydantic import BaseModel, field_validator
from datetime import datetime
from uuid import UUID


class AttendanceCreate(BaseModel):
    employee_id: UUID
    check_in: datetime
    note: str | None = None


class AttendanceUpdate(BaseModel):
    check_out: datetime | None = None
    note: str | None = None

    @field_validator("check_out",check_fields=False)
    @classmethod
    def validate_checkout(cls, value, info):
        check_in = info.data.get("check_in")
        if value and check_in and value <= check_in:
            raise ValueError("Check-out must be after check-in")
        return value

class AttendanceRead(BaseModel):
    id: UUID
    employee_id: UUID
    check_in: datetime
    check_out: datetime | None = None
    note: str | None = None