from urllib.parse import urlencode

import httpx

from app.core.config import get_settings

AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_URL = "https://oauth2.googleapis.com/token"
USERINFO_URL = "https://openidconnect.googleapis.com/v1/userinfo"


class GoogleOAuthNotConfigured(RuntimeError):
    pass


class GoogleOAuthClient:
    def __init__(self):
        settings = get_settings()
        if not settings.google_client_id or not settings.google_client_secret:
            raise GoogleOAuthNotConfigured(
                "GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET must both be set to use "
                "Google sign-in. Check your .env and recreate the container."
            )
        self._client_id = settings.google_client_id
        self._client_secret = settings.google_client_secret
        self._redirect_uri = settings.google_redirect_uri

    def build_authorization_url(self, state: str) -> str:
        params = {
            "client_id": self._client_id,
            "redirect_uri": self._redirect_uri,
            "response_type": "code",
            "scope": "openid email profile",
            "state": state,
            "access_type": "offline",
            "prompt": "select_account",
        }
        return f"{AUTH_URL}?{urlencode(params)}"

    def exchange_code_for_userinfo(self, code: str) -> dict:
        with httpx.Client(timeout=15) as client:
            token_resp = client.post(
                TOKEN_URL,
                data={
                    "client_id": self._client_id,
                    "client_secret": self._client_secret,
                    "code": code,
                    "grant_type": "authorization_code",
                    "redirect_uri": self._redirect_uri,
                },
            )
            token_resp.raise_for_status()
            access_token = token_resp.json()["access_token"]

            userinfo_resp = client.get(
                USERINFO_URL, headers={"Authorization": f"Bearer {access_token}"}
            )
            userinfo_resp.raise_for_status()
            return userinfo_resp.json()


def get_google_oauth_client() -> GoogleOAuthClient:
    return GoogleOAuthClient()
