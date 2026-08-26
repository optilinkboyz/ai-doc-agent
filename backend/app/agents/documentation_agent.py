from typing import Any

from app.agents.base_agent import BaseAgent
from app.services.llm import LLMClient


class DocumentationAgent(BaseAgent):
    """Drafts Markdown documentation from the analyzer's summary, revising
    based on QA feedback when looped back to."""

    def __init__(self, llm_client: LLMClient):
        self._llm = llm_client

    def run(self, state: dict[str, Any]) -> dict[str, Any]:
        feedback = state.get("qa_feedback") or []
        revision_note = ""
        if feedback:
            revision_note = "The previous draft was rejected for these reasons:\n- " + "\n- ".join(
                feedback
            )

        prompt = (
            f"Repository: {state['repository_full_name']}\n"
            f"Analysis:\n{state.get('analysis', '')}\n\n"
            f"{revision_note}\n\n"
            "Write Markdown documentation for this change with a title, an Overview section, "
            "a section describing what changed, and a section on impact/usage. "
            "Reference the specific file paths that changed."
        )
        documentation = self._llm.complete(
            system="You are a technical writer producing developer-facing documentation.",
            prompt=prompt,
        )
        return {"documentation": documentation}
