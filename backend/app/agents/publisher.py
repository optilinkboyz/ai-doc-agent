from typing import Any

from sqlalchemy.orm import Session

from app.agents.base_agent import BaseAgent
from app.models.document import Document
from app.services import rag
from app.services.llm import LLMClient


class PublisherAgent(BaseAgent):
    """Persists the accepted documentation and indexes it into the RAG
    knowledge base."""

    def __init__(self, db: Session, llm_client: LLMClient):
        self._db = db
        self._llm = llm_client

    def run(self, state: dict[str, Any]) -> dict[str, Any]:
        title = f"Documentation for {state['repository_full_name']}@{state['commit_sha'][:7]}"
        document = Document(
            repository_id=state["repository_id"],
            run_id=state["run_id"],
            title=title,
            content=state.get("documentation", ""),
            health_score=state.get("qa_score", 0),
        )
        self._db.add(document)
        self._db.commit()
        self._db.refresh(document)

        rag.index_document(
            document_id=document.id,
            repository_id=state["repository_id"],
            title=title,
            content=document.content,
            llm_client=self._llm,
        )

        return {"document_id": document.id}
