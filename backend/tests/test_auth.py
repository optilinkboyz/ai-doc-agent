from app.models.user import User
from app.services.google_oauth import GoogleOAuthNotConfigured


class FakeGoogleOAuthClient:
    def exchange_code_for_userinfo(self, code):
        return {"sub": "google-sub-123", "email": "new.user@example.com", "name": "New User"}


def test_login_redirects_to_google_and_sets_state_cookie(unauthenticated_client):
    response = unauthenticated_client.get("/auth/login", follow_redirects=False)
    assert response.status_code in (302, 307)
    assert "accounts.google.com" in response.headers["location"]
    assert "oauth_state" in response.cookies


def test_login_returns_clear_error_when_oauth_not_configured(unauthenticated_client, monkeypatch):
    def _raise():
        raise GoogleOAuthNotConfigured("GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET must both be set")

    monkeypatch.setattr("app.api.auth.get_google_oauth_client", _raise)

    response = unauthenticated_client.get("/auth/login", follow_redirects=False)
    assert response.status_code == 503
    assert "GOOGLE_CLIENT_ID" in response.json()["detail"]


def test_callback_rejects_mismatched_state(unauthenticated_client):
    unauthenticated_client.cookies.set("oauth_state", "expected-state")
    response = unauthenticated_client.get(
        "/auth/callback",
        params={"code": "abc", "state": "does-not-match"},
        follow_redirects=False,
    )
    assert response.status_code == 400


def test_callback_creates_user_and_issues_token(unauthenticated_client, db_session, monkeypatch):
    monkeypatch.setattr(
        "app.api.auth.get_google_oauth_client", lambda: FakeGoogleOAuthClient()
    )
    unauthenticated_client.cookies.set("oauth_state", "matching-state")

    response = unauthenticated_client.get(
        "/auth/callback",
        params={"code": "abc", "state": "matching-state"},
        follow_redirects=False,
    )
    assert response.status_code in (302, 307)
    assert "token=" in response.headers["location"]

    user = db_session.query(User).filter_by(email="new.user@example.com").first()
    assert user is not None
    assert user.role == "admin"  # first user registered becomes admin


def test_protected_route_requires_auth(unauthenticated_client):
    response = unauthenticated_client.get("/repos")
    assert response.status_code == 401


def test_me_returns_current_user_from_real_jwt(unauthenticated_client, current_user):
    from app.core.security import create_access_token

    token = create_access_token(subject=current_user.id, email=current_user.email)
    response = unauthenticated_client.get(
        "/auth/me", headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    assert response.json()["email"] == current_user.email


def test_me_rejects_bad_token(unauthenticated_client):
    response = unauthenticated_client.get(
        "/auth/me", headers={"Authorization": "Bearer not-a-real-token"}
    )
    assert response.status_code == 401


def test_google_oauth_client_rejects_missing_credentials(monkeypatch):
    from app.core.config import Settings
    from app.services.google_oauth import GoogleOAuthClient

    monkeypatch.setattr(
        "app.services.google_oauth.get_settings",
        lambda: Settings(google_client_id=None, google_client_secret=None),
    )

    try:
        GoogleOAuthClient()
        assert False, "expected GoogleOAuthNotConfigured"
    except GoogleOAuthNotConfigured:
        pass
