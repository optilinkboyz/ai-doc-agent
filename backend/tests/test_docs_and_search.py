from app.models.repository import Repository
from app.services.pipeline import run_documentation_pipeline


class FakeGitHubClient:
    def get_commit_files(self, full_name, sha):
        return [{"filename": "README.md", "status": "modified", "patch": "+x"}]

    def get_file_content(self, full_name, path, ref):
        return "readme content"


def test_documents_runs_and_search_endpoints(client, db_session, monkeypatch):
    monkeypatch.setattr(
        "app.services.pipeline.get_github_client", lambda: FakeGitHubClient()
    )

    create_resp = client.post("/repos", json={"full_name": "octocat/hello-world"})
    repository_id = create_resp.json()["id"]

    repository = db_session.get(Repository, repository_id)
    run_documentation_pipeline(db_session, repository, "abc123")

    docs_resp = client.get(f"/repos/{repository_id}/documents")
    assert docs_resp.status_code == 200
    docs = docs_resp.json()
    assert len(docs) == 1
    assert docs[0]["repository_id"] == repository_id

    runs_resp = client.get(f"/repos/{repository_id}/runs")
    assert runs_resp.status_code == 200
    assert runs_resp.json()[0]["commit_sha"] == "abc123"

    search_resp = client.get("/search", params={"q": "README", "repository_id": repository_id})
    assert search_resp.status_code == 200
    results = search_resp.json()
    assert len(results) >= 1
