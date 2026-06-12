from pydantic import BaseModel
from uuid import UUID


class MessageResponse(BaseModel):
    message: str


class CreateResponse(BaseModel):
    message: str
    id: UUID