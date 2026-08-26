from app.models.user import User


class FakeGoogleOAuthClient:
    def exchange_code_for_userinfo(self, code):
        return {"sub": "google-sub-123", "email": "new.user@example.com", "name": "New User"}


def test_login_redirects_to_google_and_sets_state_cookie(unauthenticated_client):
    response = unauthenticated_client.get("/auth/login", follow_redirects=False)
    assert response.status_code in (302, 307)
    assert "accounts.google.com" in response.headers["location"]
    assert "oauth_state" in response.cookies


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
