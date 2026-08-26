import hashlib
import hmac

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.session import get_db
from app.models.repository import Repository
from app.schemas.document import RunRead
from app.services.notifications import notify_documentation_published
from app.services.pipeline import run_documentation_pipeline

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


def _verify_signature(secret: str, body: bytes, signature_header: str | None) -> bool:
    if not signature_header or not signature_header.startswith("sha256="):
        return False
    expected = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    provided = signature_header.removeprefix("sha256=")
    return hmac.compare_digest(expected, provided)


@router.post("/github", response_model=RunRead | None)
async def github_webhook(
    request: Request,
    db: Session = Depends(get_db),
    x_hub_signature_256: str | None = Header(default=None),
    x_github_event: str | None = Header(default=None),
):
    body = await request.body()
    settings = get_settings()
    if settings.github_webhook_secret:
        if not _verify_signature(settings.github_webhook_secret, body, x_hub_signature_256):
            raise HTTPException(status_code=401, detail="Invalid webhook signature")

    if x_github_event != "push":
        return None

    payload = await request.json()
    full_name = payload.get("repository", {}).get("full_name")
    sha = payload.get("after")
    if not full_name or not sha:
        raise HTTPException(status_code=400, detail="Malformed push payload")

    repository = db.query(Repository).filter_by(full_name=full_name).first()
    if not repository:
        raise HTTPException(status_code=404, detail="Repository is not registered")

    if sha == "0000000000000000000000000000000000000000":
        return None

    run = run_documentation_pipeline(db, repository, sha)
    notify_documentation_published(repository, run)
    return run
