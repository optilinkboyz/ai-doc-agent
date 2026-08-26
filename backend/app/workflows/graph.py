from typing import Any, TypedDict

from langgraph.graph import END, StateGraph

from app.agents.analyzer import AnalyzerAgent
from app.agents.collector import CollectorAgent
from app.agents.documentation_agent import DocumentationAgent
from app.agents.publisher import PublisherAgent
from app.agents.qa import QAAgent


class PipelineState(TypedDict, total=False):
    repository_id: int
    repository_full_name: str
    commit_sha: str
    run_id: int
    changed_files: list[dict[str, Any]]
    analysis: str
    documentation: str
    qa_score: int
    qa_passed: bool
    qa_feedback: list[str]
    revisions: int
    document_id: int


def route_after_qa(state: PipelineState) -> str:
    return "publish" if state.get("qa_passed") else "document"


def build_graph(
    collector: CollectorAgent,
    analyzer: AnalyzerAgent,
    documentation_agent: DocumentationAgent,
    qa_agent: QAAgent,
    publisher: PublisherAgent,
):
    graph = StateGraph(PipelineState)
    graph.add_node("collect", collector.run)
    graph.add_node("analyze", analyzer.run)
    graph.add_node("document", documentation_agent.run)
    graph.add_node("qa", qa_agent.run)
    graph.add_node("publish", publisher.run)

    graph.set_entry_point("collect")
    graph.add_edge("collect", "analyze")
    graph.add_edge("analyze", "document")
    graph.add_edge("document", "qa")
    graph.add_conditional_edges("qa", route_after_qa, {"document": "document", "publish": "publish"})
    graph.add_edge("publish", END)

    return graph.compile()
