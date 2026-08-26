from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.agents.analyzer import AnalyzerAgent
from app.agents.collector import CollectorAgent
from app.agents.documentation_agent import DocumentationAgent
from app.agents.publisher import PublisherAgent
from app.agents.qa import QAAgent
from app.core.config import get_settings
from app.models.repository import Repository
from app.models.run import DocumentationRun, RunStatus
from app.services.github_client import get_github_client
from app.services.llm import get_llm_client
from app.workflows.graph import build_graph


def run_documentation_pipeline(
    db: Session, repository: Repository, commit_sha: str
) -> DocumentationRun:
    settings = get_settings()

    run = DocumentationRun(
        repository_id=repository.id, commit_sha=commit_sha, status=RunStatus.RUNNING
    )
    db.add(run)
    db.commit()
    db.refresh(run)

    llm_client = get_llm_client()
    graph = build_graph(
        collector=CollectorAgent(get_github_client()),
        analyzer=AnalyzerAgent(llm_client),
        documentation_agent=DocumentationAgent(llm_client),
        qa_agent=QAAgent(min_score=settings.qa_min_score, max_revisions=settings.qa_max_revisions),
        publisher=PublisherAgent(db, llm_client),
    )

    initial_state = {
        "repository_id": repository.id,
        "repository_full_name": repository.full_name,
        "commit_sha": commit_sha,
        "run_id": run.id,
        "revisions": 0,
    }

    try:
        final_state = graph.invoke(initial_state)
    except Exception as exc:
        run.status = RunStatus.FAILED
        run.error = str(exc)[:2000]
        run.completed_at = datetime.now(timezone.utc)
        db.commit()
        raise

    run.status = RunStatus.COMPLETED
    run.qa_score = final_state.get("qa_score")
    run.revisions = final_state.get("revisions", 0)
    run.completed_at = datetime.now(timezone.utc)
    repository.last_processed_sha = commit_sha
    db.commit()
    db.refresh(run)
    return run
