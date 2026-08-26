from app.models.repository import Repository
from app.models.run import DocumentationRun, RunStatus
from app.services.notifications import notify_documentation_published


def test_notify_is_noop_without_webhook_configured(monkeypatch):
    monkeypatch.setattr("app.services.notifications.get_settings", lambda: type(
        "S", (), {"slack_webhook_url": None}
    )())
    repository = Repository(id=1, full_name="a/b")
    run = DocumentationRun(id=1, repository_id=1, commit_sha="abc1234", status=RunStatus.COMPLETED, qa_score=90)

    # Should not raise even though no httpx call is stubbed.
    notify_documentation_published(repository, run)


def test_notify_posts_to_configured_webhook(monkeypatch):
    calls = []

    class FakeResponse:
        pass

    class FakeClient:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def post(self, url, json):
            calls.append((url, json))
            return FakeResponse()

    monkeypatch.setattr("app.services.notifications.httpx.Client", lambda timeout: FakeClient())
    monkeypatch.setattr(
        "app.services.notifications.get_settings",
        lambda: type("S", (), {"slack_webhook_url": "https://hooks.slack.test/abc"})(),
    )

    repository = Repository(id=1, full_name="octocat/hello-world")
    run = DocumentationRun(
        id=1, repository_id=1, commit_sha="abcdef1234", status=RunStatus.COMPLETED, qa_score=88
    )

    notify_documentation_published(repository, run)

    assert len(calls) == 1
    url, payload = calls[0]
    assert url == "https://hooks.slack.test/abc"
    assert "octocat/hello-world" in payload["text"]
