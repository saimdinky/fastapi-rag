"""
RAG retriever -- the glue between vector search and LLM generation.

retrieve()       -> returns raw chunks (semantic search only)
query_with_llm() -> full RAG: retrieve context then generate an answer
"""

from typing import Any

from custom_logger import get_logger_no_request
from rag.config import get_embedder, get_llm, get_vector_store
from rag.embeddings.base import BaseEmbedder
from rag.llm.base import BaseLLM
from rag.vectorstore.base import BaseVectorStore

logger = get_logger_no_request(__name__)

RAG_SYSTEM_PROMPT = (
    "You are a helpful assistant that answers questions based on the provided context.\n"
    "Use ONLY the information from the context below to answer. "
    "If the context does not contain enough information, say so clearly.\n"
    "Do not make up information. Cite relevant parts of the context when possible."
)


def retrieve(
    query: str,
    k: int = 5,
    category: str | None = None,
    title: str | None = None,
    source: str | None = None,
    embedder: BaseEmbedder | None = None,
    store: BaseVectorStore | None = None,
) -> list[dict]:
    """Embed the query and perform filtered semantic search. Returns raw chunks."""
    try:
        logger.info("retrieve start query=%s k=%d", query[:80] if query else "", k)
        _embedder = embedder or get_embedder()
        _store = store or get_vector_store()
        query_vector = _embedder.embed_query(query)

        filters: dict[str, Any] = {}
        if category:
            filters["category"] = category
        if title:
            filters["title"] = title
        if source:
            filters["source"] = source

        results = _store.search(
            query_vector=query_vector,
            k=k,
            filters=filters or None,
        )
        logger.info("retrieve done hits=%d", len(results))
        return results
    except Exception as e:
        logger.exception("retrieve failed: %s", e)
        raise


def query_with_llm(
    query: str,
    k: int = 5,
    category: str | None = None,
    title: str | None = None,
    source: str | None = None,
    embedder: BaseEmbedder | None = None,
    store: BaseVectorStore | None = None,
    llm: BaseLLM | None = None,
) -> dict[str, Any]:
    """Full RAG pipeline: retrieve context chunks, then generate an answer."""
    try:
        logger.info("query_with_llm start query=%s k=%d", query[:80] if query else "", k)
        chunks = retrieve(
            query=query,
            k=k,
            category=category,
            title=title,
            source=source,
            embedder=embedder,
            store=store,
        )

        if not chunks:
            logger.info("query_with_llm no chunks found")
            return {"answer": "No relevant context found for your query.", "sources": []}

        context_parts = [f"[{i}] {c['text']}" for i, c in enumerate(chunks, 1)]
        context_text = "\n\n".join(context_parts)
        user_prompt = f"Context:\n{context_text}\n\nQuestion: {query}"

        _llm = llm or get_llm()
        answer = _llm.generate(system_prompt=RAG_SYSTEM_PROMPT, user_prompt=user_prompt)

        sources = [
            {"text": c["text"], "metadata": c["metadata"], "score": c["score"]}
            for c in chunks
        ]
        logger.info("query_with_llm done")
        return {"answer": answer, "sources": sources}
    except Exception as e:
        logger.exception("query_with_llm failed: %s", e)
        raise
