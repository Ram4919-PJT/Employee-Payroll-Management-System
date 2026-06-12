from datetime import datetime
from pydantic import BaseModel
from uuid import UUID


class AuditLogRead(BaseModel):
    id: UUID
    authorized_user: str
    security_event: str
    access_point: str
    ip_address: str | None = None
    status: str
    timestamp: datetime


class AuditLogCreate(BaseModel):
    authorized_user: str
    security_event: str
    access_point: str
    ip_address: str | None = None
    status: str = "Success"