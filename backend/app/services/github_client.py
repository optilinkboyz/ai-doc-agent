import base64

import httpx

from app.core.config import get_settings

GITHUB_API = "https://api.github.com"


class GitHubClient:
    """Thin wrapper over the GitHub REST API used to pull the content of
    files changed by a push, so the pipeline has real source to summarize.
    """

    def __init__(self, token: str | None = None):
        settings = get_settings()
        self._token = token or settings.github_token

    def _headers(self) -> dict[str, str]:
        headers = {"Accept": "application/vnd.github+json"}
        if self._token:
            headers["Authorization"] = f"Bearer {self._token}"
        return headers

    def get_branch_head_sha(self, full_name: str, branch: str) -> str:
        url = f"{GITHUB_API}/repos/{full_name}/commits/{branch}"
        with httpx.Client(timeout=15) as client:
            resp = client.get(url, headers=self._headers())
            resp.raise_for_status()
            return resp.json()["sha"]

    def get_commit_files(self, full_name: str, sha: str) -> list[dict]:
        url = f"{GITHUB_API}/repos/{full_name}/commits/{sha}"
        with httpx.Client(timeout=15) as client:
            resp = client.get(url, headers=self._headers())
            resp.raise_for_status()
            return resp.json().get("files", [])

    def get_file_content(self, full_name: str, path: str, ref: str) -> str:
        url = f"{GITHUB_API}/repos/{full_name}/contents/{path}"
        with httpx.Client(timeout=15) as client:
            resp = client.get(url, headers=self._headers(), params={"ref": ref})
            resp.raise_for_status()
            data = resp.json()
            if data.get("encoding") == "base64":
                return base64.b64decode(data["content"]).decode("utf-8", errors="replace")
            return data.get("content", "")


def get_github_client() -> GitHubClient:
    return GitHubClient()
