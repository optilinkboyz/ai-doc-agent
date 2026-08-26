from typing import Any

from app.agents.base_agent import BaseAgent


class QAAgent(BaseAgent):
    """Scores a documentation draft against structural quality checks and
    decides whether it's good enough to publish or needs another revision.

    Deterministic and heuristic rather than LLM-judged, so the pipeline's
    accept/revise decision stays testable and doesn't depend on parsing
    free-form model output.
    """

    def __init__(self, min_score: int = 70, max_revisions: int = 2):
        self._min_score = min_score
        self._max_revisions = max_revisions

    def run(self, state: dict[str, Any]) -> dict[str, Any]:
        content = state.get("documentation", "")
        score, feedback = self._score(content, state.get("changed_files", []))

        revisions = state.get("revisions", 0)
        passed = score >= self._min_score or revisions >= self._max_revisions
        if not passed:
            revisions += 1

        return {
            "qa_score": score,
            "qa_feedback": feedback,
            "qa_passed": passed,
            "revisions": revisions,
        }

    def _score(self, content: str, changed_files: list[dict]) -> tuple[int, list[str]]:
        feedback: list[str] = []
        score = 100

        if len(content.strip()) < 80:
            score -= 40
            feedback.append("Documentation is too short; add more detail.")

        if "#" not in content:
            score -= 15
            feedback.append("Add Markdown headings to structure the document.")

        if "overview" not in content.lower():
            score -= 10
            feedback.append("Include an Overview section.")

        if changed_files and not any(f["path"] in content for f in changed_files):
            score -= 20
            feedback.append("Reference the specific files that changed.")

        return max(score, 0), feedback
