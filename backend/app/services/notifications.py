import logging

import httpx

from app.core.config import get_settings
from app.models.repository import Repository
from app.models.run import DocumentationRun

logger = logging.getLogger("documind.notifications")


def notify_documentation_published(repository: Repository, run: DocumentationRun) -> None:
    """Posts a Slack notification when a documentation run completes.

    Uses the owning department's webhook if configured, falling back to a
    platform-wide webhook. A no-op (never raises) when neither is set, so a
    missing integration never breaks the documentation pipeline itself.
    """
    webhook_url = None
    if repository.department is not None:
        webhook_url = repository.department.slack_webhook_url
    if not webhook_url:
        webhook_url = get_settings().slack_webhook_url

    if not webhook_url:
        return

    status_emoji = ":white_check_mark:" if run.status == "completed" else ":x:"
    text = (
        f"{status_emoji} Documentation run for *{repository.full_name}* "
        f"(`{run.commit_sha[:7]}`) {run.status} -- QA score {run.qa_score}"
    )

    try:
        with httpx.Client(timeout=10) as client:
            client.post(webhook_url, json={"text": text})
    except httpx.HTTPError:
        logger.warning("Failed to send Slack notification for run %s", run.id, exc_info=True)
