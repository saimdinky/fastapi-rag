from abc import ABC, abstractmethod
from typing import Any


class BaseVectorStore(ABC):
    @abstractmethod
    def add(
        self,
        vectors: list[list[float]],
        documents: list[str],
        metadatas: list[dict[str, Any]],
        sparse_vectors: list[tuple[list[int], list[float]]] | None = None,
    ) -> list[str]:
        ...

    @abstractmethod
    def search(
        self,
        query_vector: list[float],
        k: int = 5,
        filters: dict[str, Any] | None = None,
    ) -> list[dict]:
        # each hit is {"id", "text", "metadata", "score"}
        ...

    @abstractmethod
    def hybrid_search(
        self,
        query_vector: list[float],
        sparse_vector: tuple[list[int], list[float]],
        k: int = 5,
        prefetch_limit: int = 50,
        filters: dict[str, Any] | None = None,
    ) -> list[dict]:
        ...

    @abstractmethod
    def delete_by_document_id(self, document_id: int) -> int:
        ...
