from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.document import Document
from app.models.repository import Repository
from app.models.run import DocumentationRun, RunStatus


def platform_overview(db: Session) -> dict:
    total_repositories = db.query(Repository).count()
    total_documents = db.query(Document).count()
    average_score = db.query(func.avg(Document.health_score)).scalar() or 0
    total_runs = db.query(DocumentationRun).count()
    failed_runs = db.query(DocumentationRun).filter_by(status=RunStatus.FAILED).count()

    return {
        "total_repositories": total_repositories,
        "total_documents": total_documents,
        "average_health_score": round(float(average_score), 1),
        "total_runs": total_runs,
        "failed_runs": failed_runs,
    }


def repository_analytics(db: Session, repository_id: int) -> dict:
    runs = (
        db.query(DocumentationRun)
        .filter_by(repository_id=repository_id)
        .order_by(DocumentationRun.created_at.asc())
        .all()
    )
    scores = [run.qa_score for run in runs if run.qa_score is not None]
    trend = [
        {
            "run_id": run.id,
            "commit_sha": run.commit_sha,
            "score": run.qa_score,
            "status": run.status,
            "created_at": run.created_at,
        }
        for run in runs
    ]

    return {
        "repository_id": repository_id,
        "run_count": len(runs),
        "average_score": round(sum(scores) / len(scores), 1) if scores else None,
        "average_revisions": round(sum(run.revisions for run in runs) / len(runs), 2) if runs else 0,
        "trend": trend,
    }


def knowledge_gaps(db: Session, threshold: int, limit: int) -> list[dict]:
    documents = (
        db.query(Document)
        .filter(Document.health_score < threshold)
        .order_by(Document.health_score.asc())
        .limit(limit)
        .all()
    )
    return [
        {
            "document_id": document.id,
            "repository_id": document.repository_id,
            "title": document.title,
            "health_score": document.health_score,
        }
        for document in documents
    ]
