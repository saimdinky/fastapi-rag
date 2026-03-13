from abc import ABC, abstractmethod
from typing import Any


class BaseVectorStore(ABC):
    """Provider-agnostic interface for vector databases."""

    @abstractmethod
    def add(
        self,
        vectors: list[list[float]],
        documents: list[str],
        metadatas: list[dict[str, Any]],
    ) -> list[str]:
        """Store vectors with associated text and metadata. Returns point IDs."""
        ...

    @abstractmethod
    def search(
        self,
        query_vector: list[float],
        k: int = 5,
        filters: dict[str, Any] | None = None,
    ) -> list[dict]:
        """Similarity search. Returns list of {id, text, metadata, score}."""
        ...

    @abstractmethod
    def delete_by_document_id(self, document_id: int) -> int:
        """Delete all vectors belonging to a document. Returns count deleted."""
        ...
