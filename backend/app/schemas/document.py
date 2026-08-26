from datetime import datetime

from pydantic import BaseModel, ConfigDict


class DocumentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    repository_id: int
    run_id: int
    title: str
    content: str
    health_score: int
    created_at: datetime


class RunRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    repository_id: int
    commit_sha: str
    status: str
    qa_score: int | None
    revisions: int
    error: str | None
    created_at: datetime
    completed_at: datetime | None


class SearchResult(BaseModel):
    id: str
    content: str
    metadata: dict
    distance: float | None
