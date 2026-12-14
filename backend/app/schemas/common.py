from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    database: str
    environment: str


class MessageResponse(BaseModel):
    message: str
