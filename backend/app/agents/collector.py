from typing import Any

from app.agents.base_agent import BaseAgent
from app.services.github_client import GitHubClient

MAX_FILE_CHARS = 8000


class CollectorAgent(BaseAgent):
    """Pulls the content of files changed in a commit from GitHub."""

    def __init__(self, github_client: GitHubClient):
        self._github = github_client

    def run(self, state: dict[str, Any]) -> dict[str, Any]:
        full_name = state["repository_full_name"]
        sha = state["commit_sha"]

        changed_files = []
        for file_info in self._github.get_commit_files(full_name, sha):
            if file_info.get("status") == "removed":
                continue
            path = file_info["filename"]
            try:
                content = self._github.get_file_content(full_name, path, sha)
            except Exception:
                content = file_info.get("patch", "")
            changed_files.append(
                {
                    "path": path,
                    "status": file_info.get("status", "modified"),
                    "content": content[:MAX_FILE_CHARS],
                }
            )

        return {"changed_files": changed_files}
