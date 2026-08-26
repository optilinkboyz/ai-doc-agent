from typing import Any

from app.agents.base_agent import BaseAgent
from app.services.llm import LLMClient


class AnalyzerAgent(BaseAgent):
    """Summarizes what changed in a commit and why it matters."""

    def __init__(self, llm_client: LLMClient):
        self._llm = llm_client

    def run(self, state: dict[str, Any]) -> dict[str, Any]:
        files = state.get("changed_files", [])
        files_summary = (
            "\n\n".join(
                f"### {f['path']} ({f['status']})\n```\n{f['content'][:2000]}\n```" for f in files
            )
            or "No file contents were available for this commit."
        )
        prompt = (
            f"Repository: {state['repository_full_name']}\n"
            f"Commit: {state['commit_sha']}\n\n"
            f"Changed files:\n{files_summary}\n\n"
            "Summarize what changed and why it matters for someone documenting this codebase."
        )
        analysis = self._llm.complete(
            system="You are a senior engineer analyzing a code change for documentation purposes.",
            prompt=prompt,
        )
        return {"analysis": analysis}
