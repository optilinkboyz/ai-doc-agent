from app.models.repository import Repository
from app.models.run import RunStatus
from app.services import rag
from app.services.pipeline import run_documentation_pipeline


class FakeGitHubClient:
    def get_commit_files(self, full_name, sha):
        return [
            {"filename": "README.md", "status": "modified", "patch": "+added a line"},
            {"filename": "app/main.py", "status": "modified", "patch": "+added an endpoint"},
        ]

    def get_file_content(self, full_name, path, ref):
        return f"content of {path} at {ref}"


def test_pipeline_runs_end_to_end_and_indexes_for_search(db_session, monkeypatch):
    monkeypatch.setattr(
        "app.services.pipeline.get_github_client", lambda: FakeGitHubClient()
    )

    repository = Repository(full_name="octocat/hello-world")
    db_session.add(repository)
    db_session.commit()
    db_session.refresh(repository)

    run = run_documentation_pipeline(db_session, repository, "deadbeef")

    assert run.status == RunStatus.COMPLETED
    assert run.qa_score is not None
    assert run.document is not None
    assert len(run.document.content) > 0
    assert repository.last_processed_sha == "deadbeef"

    # The mock LLM never satisfies the QA heuristics, so the loop should run
    # to the configured cap and still complete rather than hang forever.
    assert run.revisions == 2

    results = rag.search(query="README.md", repository_id=repository.id)
    assert any(r["metadata"]["document_id"] == run.document.id for r in results)


def test_pipeline_marks_run_failed_on_collector_error(db_session, monkeypatch):
    class ExplodingGitHubClient:
        def get_commit_files(self, full_name, sha):
            raise RuntimeError("GitHub is down")

    monkeypatch.setattr(
        "app.services.pipeline.get_github_client", lambda: ExplodingGitHubClient()
    )

    repository = Repository(full_name="octocat/broken")
    db_session.add(repository)
    db_session.commit()
    db_session.refresh(repository)

    try:
        run_documentation_pipeline(db_session, repository, "badsha")
    except RuntimeError:
        pass

    from app.models.run import DocumentationRun

    run = db_session.query(DocumentationRun).filter_by(repository_id=repository.id).first()
    assert run.status == RunStatus.FAILED
    assert "GitHub is down" in run.error
