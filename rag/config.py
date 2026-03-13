"""
Central RAG configuration.

Factory functions that read env vars and return the configured provider
for embeddings, LLM, and vector store.  Each is a singleton (cached).

Env vars
--------
EMBEDDING_PROVIDER : huggingface | gemini | openai  (default: huggingface)
EMBEDDING_MODEL    : model name override             (default per provider)
LLM_PROVIDER       : gemini | openai | anthropic     (default: gemini)
LLM_MODEL          : model name override             (default per provider)
VECTOR_STORE_PROVIDER : qdrant                        (default: qdrant)
"""

import os
from functools import lru_cache

from custom_logger import get_logger_no_request
from rag.embeddings.base import BaseEmbedder
from rag.llm.base import BaseLLM
from rag.vectorstore.base import BaseVectorStore

logger = get_logger_no_request(__name__)


@lru_cache(maxsize=1)
def get_embedder() -> BaseEmbedder:
    provider = os.getenv("EMBEDDING_PROVIDER", "huggingface").lower()
    model = os.getenv("EMBEDDING_MODEL", "")

    if provider == "huggingface":
        from rag.embeddings.huggingface import HuggingFaceEmbedder
        model = model or "BAAI/bge-m3"
        logger.info("Initializing HuggingFace embedder: %s", model)
        return HuggingFaceEmbedder(model_name=model)

    if provider == "gemini":
        from rag.embeddings.gemini import GeminiEmbedder
        model = model or "gemini-embedding-exp-03-07"
        logger.info("Initializing Gemini embedder: %s", model)
        return GeminiEmbedder(model_name=model)

    if provider == "openai":
        from rag.embeddings.openai import OpenAIEmbedder
        model = model or "text-embedding-3-small"
        logger.info("Initializing OpenAI embedder: %s", model)
        return OpenAIEmbedder(model_name=model)

    raise ValueError(f"Unknown EMBEDDING_PROVIDER: {provider}")


@lru_cache(maxsize=1)
def get_llm() -> BaseLLM:
    provider = os.getenv("LLM_PROVIDER", "gemini").lower()
    model = os.getenv("LLM_MODEL", "")

    if provider == "gemini":
        from rag.llm.gemini import GeminiLLM
        model = model or "gemini-2.0-flash"
        logger.info("Initializing Gemini LLM: %s", model)
        return GeminiLLM(model_name=model)

    if provider == "openai":
        from rag.llm.openai import OpenAILLM
        model = model or "gpt-4o-mini"
        logger.info("Initializing OpenAI LLM: %s", model)
        return OpenAILLM(model_name=model)

    if provider == "anthropic":
        from rag.llm.anthropic import AnthropicLLM
        model = model or "claude-sonnet-4-20250514"
        logger.info("Initializing Anthropic LLM: %s", model)
        return AnthropicLLM(model_name=model)

    raise ValueError(f"Unknown LLM_PROVIDER: {provider}")


@lru_cache(maxsize=1)
def get_vector_store() -> BaseVectorStore:
    provider = os.getenv("VECTOR_STORE_PROVIDER", "qdrant").lower()

    if provider == "qdrant":
        from rag.vectorstore.qdrant import QdrantVectorStore
        url = os.getenv("QDRANT_URL", "http://localhost:6333")
        api_key = os.getenv("QDRANT_API_KEY") or None
        collection = os.getenv("QDRANT_COLLECTION", "rag_documents")
        embedder = get_embedder()
        logger.info("Initializing Qdrant vector store: %s collection=%s", url, collection)
        return QdrantVectorStore(
            url=url,
            api_key=api_key,
            collection_name=collection,
            vector_dimension=embedder.dimension,
        )

    raise ValueError(f"Unknown VECTOR_STORE_PROVIDER: {provider}")


# ---------------------------------------------------------------------------
# FastAPI dependencies (yield singletons for DI in routes; overridable in tests)
# ---------------------------------------------------------------------------

def get_embedder_dep():
    """FastAPI Depends: yields the configured embedder singleton."""
    yield get_embedder()


def get_llm_dep():
    """FastAPI Depends: yields the configured LLM singleton."""
    yield get_llm()


def get_vector_store_dep():
    """FastAPI Depends: yields the configured vector store singleton."""
    yield get_vector_store()
