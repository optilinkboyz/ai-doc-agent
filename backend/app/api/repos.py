import httpx
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.document import Document
from app.models.repository import Repository
from app.models.run import DocumentationRun
from app.models.user import User
from app.schemas.analytics import RepositoryAnalytics
from app.schemas.document import DocumentRead, RunRead
from app.schemas.repository import RepositoryCreate, RepositoryRead
from app.services import analytics
from app.services.github_client import get_github_client
from app.services.notifications import notify_documentation_published
from app.services.pipeline import run_documentation_pipeline

router = APIRouter(prefix="/repos", tags=["repositories"])


@router.post("", response_model=RepositoryRead, status_code=201)
def register_repository(
    payload: RepositoryCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    existing = db.query(Repository).filter_by(full_name=payload.full_name).first()
    if existing:
        raise HTTPException(status_code=409, detail="Repository already registered")

    repository = Repository(
        full_name=payload.full_name,
        default_branch=payload.default_branch,
        department_id=user.department_id,
    )
    db.add(repository)
    db.commit()
    db.refresh(repository)
    return repository


@router.get("", response_model=list[RepositoryRead])
def list_repositories(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    query = db.query(Repository)
    if user.role != "admin" and user.department_id is not None:
        query = query.filter(
            (Repository.department_id == user.department_id) | (Repository.department_id.is_(None))
        )
    return query.order_by(Repository.created_at.desc()).all()


@router.get("/{repository_id}", response_model=RepositoryRead)
def get_repository(
    repository_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    repository = db.get(Repository, repository_id)
    if not repository:
        raise HTTPException(status_code=404, detail="Repository not found")
    return repository


@router.post("/{repository_id}/sync", response_model=RunRead)
def sync_repository(
    repository_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    """Manually trigger a documentation run against the latest commit on the
    default branch -- useful for demos and repos without a webhook wired up.
    """
    repository = db.get(Repository, repository_id)
    if not repository:
        raise HTTPException(status_code=404, detail="Repository not found")

    try:
        sha = get_github_client().get_branch_head_sha(repository.full_name, repository.default_branch)
    except httpx.HTTPStatusError as exc:
        raise HTTPException(
            status_code=502, detail=f"Could not fetch latest commit from GitHub: {exc}"
        ) from exc

    run = run_documentation_pipeline(db, repository, sha)
    notify_documentation_published(repository, run)
    return run


@router.get("/{repository_id}/documents", response_model=list[DocumentRead])
def list_documents(
    repository_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    return (
        db.query(Document)
        .filter_by(repository_id=repository_id)
        .order_by(Document.created_at.desc())
        .all()
    )


@router.get("/{repository_id}/runs", response_model=list[RunRead])
def list_runs(
    repository_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    return (
        db.query(DocumentationRun)
        .filter_by(repository_id=repository_id)
        .order_by(DocumentationRun.created_at.desc())
        .all()
    )


@router.get("/{repository_id}/analytics", response_model=RepositoryAnalytics)
def repository_analytics(
    repository_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    if not db.get(Repository, repository_id):
        raise HTTPException(status_code=404, detail="Repository not found")
    return analytics.repository_analytics(db, repository_id)
