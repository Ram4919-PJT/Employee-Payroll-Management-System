from pydantic import BaseModel, field_validator
from datetime import datetime
from uuid import UUID


class DepartmentCreate(BaseModel):
    name: str
    description: str | None = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        if not value.strip():
            raise ValueError("Department name cannot be empty")
        if len(value) < 3:
            raise ValueError("Department name must be at least 3 characters")
        return value


class DepartmentUpdate(BaseModel):
    name: str | None = None
    description: str | None = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        if value is None:
            return value
        if not value.strip():
            raise ValueError("Department name cannot be empty")
        if len(value) < 3:
            raise ValueError("Department name must be at least 3 characters")
        return value


class DepartmentRead(BaseModel):
    id: UUID
    name: str
    description: str | None = None
    created_at: datetime