# Agents

The documentation pipeline is a `langgraph` `StateGraph` (`backend/app/workflows/graph.py`)
over a shared `PipelineState` dict. Each agent is a plain class with a
`run(state) -> dict` method that returns the partial state update to merge in
-- the standard LangGraph node convention (`backend/app/agents/base_agent.py`).

```mermaid
stateDiagram-v2
    [*] --> Collect
    Collect --> Analyze
    Analyze --> Document
    Document --> QA
    QA --> Document: rejected, revisions < max
    QA --> Publish: passed OR revisions == max
    Publish --> [*]
```

## Collector (`agents/collector.py`)

Fetches the content of every non-removed file changed in the target commit
via the GitHub REST API (`services/github_client.py`). Output: `changed_files`,
a list of `{path, status, content}`.

## Analyzer (`agents/analyzer.py`)

Sends the changed files to the LLM and asks it to summarize what changed and
why it matters for documentation purposes. Output: `analysis` (free text).

## Documentation (`agents/documentation_agent.py`)

Drafts Markdown documentation from the analysis. On a revision loop, it also
receives the QA agent's feedback list and is asked to address it. Output:
`documentation` (Markdown string).

## QA (`agents/qa.py`)

Deterministic, not LLM-judged -- scores the draft against structural checks
(minimum length, has headings, has an Overview section, references the
changed file paths) rather than parsing free-form model output, so the
accept/revise decision is reproducible and unit-testable. Loops back to
Documentation up to `QA_MAX_REVISIONS` times; after that, it force-passes so
the pipeline always terminates rather than looping forever on a model that
never satisfies the heuristics. Output: `qa_score`, `qa_feedback`,
`qa_passed`, `revisions`.

## Publisher (`agents/publisher.py`)

Persists the `Document` row (with the final QA score as its `health_score`)
and indexes its content into ChromaDB for `/search`. Output: `document_id`.

## Why a heuristic QA gate instead of an LLM judge

An LLM-as-judge would need reliable structured output parsing and would make
the revision loop's termination behavior depend on model output stability.
The heuristic gate makes the loop's behavior (and its tests) deterministic
regardless of which LLM -- or the offline mock -- is behind `services/llm.py`.
