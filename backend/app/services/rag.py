from functools import lru_cache

import chromadb
from chromadb import Documents, EmbeddingFunction, Embeddings

from app.core.config import get_settings
from app.services.llm import LLMClient, get_llm_client

COLLECTION_NAME = "documentation"


class LLMEmbeddingFunction(EmbeddingFunction):
    """Adapts our LLMClient (real or mock) to Chroma's embedding interface."""

    def __init__(self, llm_client: LLMClient):
        self._llm_client = llm_client

    def __call__(self, input: Documents) -> Embeddings:
        return self._llm_client.embed(list(input))

    @staticmethod
    def name() -> str:
        return "documind-llm-embedding"


@lru_cache
def get_chroma_client() -> chromadb.ClientAPI:
    settings = get_settings()
    return chromadb.PersistentClient(path=settings.chroma_persist_dir)


def get_collection(llm_client: LLMClient | None = None):
    client = get_chroma_client()
    embedding_function = LLMEmbeddingFunction(llm_client or get_llm_client())
    return client.get_or_create_collection(
        name=COLLECTION_NAME, embedding_function=embedding_function
    )


def index_document(
    document_id: int,
    repository_id: int,
    title: str,
    content: str,
    llm_client: LLMClient | None = None,
) -> None:
    collection = get_collection(llm_client)
    collection.upsert(
        ids=[f"doc-{document_id}"],
        documents=[content],
        metadatas=[{"repository_id": repository_id, "document_id": document_id, "title": title}],
    )


def search(
    query: str,
    top_k: int = 5,
    repository_id: int | None = None,
    llm_client: LLMClient | None = None,
) -> list[dict]:
    collection = get_collection(llm_client)
    if collection.count() == 0:
        return []
    where = {"repository_id": repository_id} if repository_id is not None else None
    results = collection.query(query_texts=[query], n_results=min(top_k, collection.count()), where=where)

    hits = []
    ids = results.get("ids", [[]])[0]
    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]
    for doc_id, document, metadata, distance in zip(ids, documents, metadatas, distances):
        hits.append(
            {
                "id": doc_id,
                "content": document,
                "metadata": metadata,
                "distance": distance,
            }
        )
    return hits
