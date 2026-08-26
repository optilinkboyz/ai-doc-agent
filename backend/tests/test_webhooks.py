import hashlib
import hmac
import json

from app.core.config import Settings
from app.models.repository import Repository

WEBHOOK_SECRET = "test-webhook-secret"


class FakeGitHubClient:
    def get_commit_files(self, full_name, sha):
        return [{"filename": "README.md", "status": "modified", "patch": "+x"}]

    def get_file_content(self, full_name, path, ref):
        return "some file content"


def _sign(body: bytes) -> str:
    digest = hmac.new(WEBHOOK_SECRET.encode(), body, hashlib.sha256).hexdigest()
    return f"sha256={digest}"


def _patch_secret(monkeypatch):
    settings = Settings(github_webhook_secret=WEBHOOK_SECRET)
    monkeypatch.setattr("app.api.webhooks.get_settings", lambda: settings)


def test_webhook_rejects_bad_signature(client, monkeypatch):
    _patch_secret(monkeypatch)
    body = json.dumps({"repository": {"full_name": "a/b"}, "after": "sha"}).encode()

    response = client.post(
        "/webhooks/github",
        content=body,
        headers={
            "X-Hub-Signature-256": "sha256=deadbeef",
            "X-GitHub-Event": "push",
            "Content-Type": "application/json",
        },
    )
    assert response.status_code == 401


def test_webhook_rejects_unregistered_repository(client, monkeypatch):
    _patch_secret(monkeypatch)
    body = json.dumps({"repository": {"full_name": "unknown/repo"}, "after": "sha"}).encode()

    response = client.post(
        "/webhooks/github",
        content=body,
        headers={
            "X-Hub-Signature-256": _sign(body),
            "X-GitHub-Event": "push",
            "Content-Type": "application/json",
        },
    )
    assert response.status_code == 404


def test_webhook_ignores_non_push_events(client, monkeypatch):
    _patch_secret(monkeypatch)
    body = json.dumps({"repository": {"full_name": "a/b"}, "after": "sha"}).encode()

    response = client.post(
        "/webhooks/github",
        content=body,
        headers={
            "X-Hub-Signature-256": _sign(body),
            "X-GitHub-Event": "ping",
            "Content-Type": "application/json",
        },
    )
    assert response.status_code == 200
    assert response.json() is None


def test_webhook_triggers_pipeline_on_push(client, monkeypatch, db_session):
    _patch_secret(monkeypatch)
    monkeypatch.setattr(
        "app.services.pipeline.get_github_client", lambda: FakeGitHubClient()
    )

    repository = Repository(full_name="octocat/hello-world")
    db_session.add(repository)
    db_session.commit()

    body = json.dumps(
        {"repository": {"full_name": "octocat/hello-world"}, "after": "deadbeef"}
    ).encode()

    response = client.post(
        "/webhooks/github",
        content=body,
        headers={
            "X-Hub-Signature-256": _sign(body),
            "X-GitHub-Event": "push",
            "Content-Type": "application/json",
        },
    )
    assert response.status_code == 200
    assert response.json()["status"] == "completed"
