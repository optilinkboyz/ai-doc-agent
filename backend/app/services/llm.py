from abc import ABC, abstractmethod

from app.core.config import get_settings


class LLMClient(ABC):
    @abstractmethod
    def complete(self, system: str, prompt: str) -> str: ...

    @abstractmethod
    def embed(self, texts: list[str]) -> list[list[float]]: ...


class OpenAILLMClient(LLMClient):
    def __init__(self, api_key: str, model: str, embedding_model: str):
        from openai import OpenAI

        self._client = OpenAI(api_key=api_key)
        self._model = model
        self._embedding_model = embedding_model

    def complete(self, system: str, prompt: str) -> str:
        response = self._client.chat.completions.create(
            model=self._model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
        )
        return response.choices[0].message.content or ""

    def embed(self, texts: list[str]) -> list[list[float]]:
        response = self._client.embeddings.create(model=self._embedding_model, input=texts)
        return [item.embedding for item in response.data]


class MockLLMClient(LLMClient):
    """Deterministic, offline stand-in used when no API key is configured.

    Keeps the pipeline fully runnable (and testable in CI) without live
    credentials. Swapped for OpenAILLMClient automatically once
    OPENAI_API_KEY is set.
    """

    def complete(self, system: str, prompt: str) -> str:
        return f"[mock-llm response for prompt of {len(prompt)} chars]"

    def embed(self, texts: list[str]) -> list[list[float]]:
        return [_hash_embedding(text) for text in texts]


def _hash_embedding(text: str, dims: int = 32) -> list[float]:
    import hashlib

    digest = hashlib.sha256(text.encode("utf-8")).digest()
    return [(digest[i % len(digest)] / 255.0) for i in range(dims)]


def get_llm_client() -> LLMClient:
    settings = get_settings()
    if settings.openai_api_key:
        return OpenAILLMClient(
            api_key=settings.openai_api_key,
            model=settings.llm_model,
            embedding_model=settings.embedding_model,
        )
    return MockLLMClient()
