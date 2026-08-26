from app.models.repository import Repository
from app.services.pipeline import run_documentation_pipeline


class FakeGitHubClient:
    def get_commit_files(self, full_name, sha):
        return [{"filename": "README.md", "status": "modified", "patch": "+x"}]

    def get_file_content(self, full_name, path, ref):
        return "readme content"


def _run_pipeline(db_session, monkeypatch, full_name="octocat/hello-world", sha="abc123"):
    monkeypatch.setattr(
        "app.services.pipeline.get_github_client", lambda: FakeGitHubClient()
    )
    repository = db_session.query(Repository).filter_by(full_name=full_name).first()
    if not repository:
        repository = Repository(full_name=full_name)
        db_session.add(repository)
        db_session.commit()
        db_session.refresh(repository)
    return run_documentation_pipeline(db_session, repository, sha), repository


def test_overview_reflects_pipeline_runs(client, db_session, monkeypatch):
    _run_pipeline(db_session, monkeypatch)

    response = client.get("/analytics/overview")
    assert response.status_code == 200
    body = response.json()
    assert body["total_repositories"] == 1
    assert body["total_documents"] == 1
    assert body["total_runs"] == 1


def test_repository_analytics_returns_trend(client, db_session, monkeypatch):
    run, repository = _run_pipeline(db_session, monkeypatch)

    response = client.get(f"/repos/{repository.id}/analytics")
    assert response.status_code == 200
    body = response.json()
    assert body["run_count"] == 1
    assert len(body["trend"]) == 1
    assert body["trend"][0]["run_id"] == run.id


def test_gaps_lists_low_scoring_documents(client, db_session, monkeypatch):
    _run_pipeline(db_session, monkeypatch)

    response = client.get("/analytics/gaps", params={"threshold": 100})
    assert response.status_code == 200
    gaps = response.json()
    assert len(gaps) == 1
    assert gaps[0]["health_score"] < 100


def test_analytics_requires_auth(unauthenticated_client):
    response = unauthenticated_client.get("/analytics/overview")
    assert response.status_code == 401
