from datetime import datetime

from pydantic import BaseModel, ConfigDict


class DepartmentCreate(BaseModel):
    name: str
    slack_webhook_url: str | None = None


class DepartmentUpdate(BaseModel):
    name: str | None = None
    slack_webhook_url: str | None = None


class DepartmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slack_webhook_url: str | None
    created_at: datetime


class UserUpdate(BaseModel):
    role: str | None = None
    department_id: int | None = None
