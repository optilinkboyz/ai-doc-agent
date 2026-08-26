from datetime import datetime

from pydantic import BaseModel


class PlatformOverview(BaseModel):
    total_repositories: int
    total_documents: int
    average_health_score: float
    total_runs: int
    failed_runs: int


class TrendPoint(BaseModel):
    run_id: int
    commit_sha: str
    score: int | None
    status: str
    created_at: datetime


class RepositoryAnalytics(BaseModel):
    repository_id: int
    run_count: int
    average_score: float | None
    average_revisions: float
    trend: list[TrendPoint]


class KnowledgeGap(BaseModel):
    document_id: int
    repository_id: int
    title: str
    health_score: int
