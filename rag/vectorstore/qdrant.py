import uuid
from typing import Any

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct,
    Filter,
    FilterSelector,
    FieldCondition,
    MatchValue,
)

from custom_logger import get_logger_no_request
from rag.vectorstore.base import BaseVectorStore

logger = get_logger_no_request(__name__)


class QdrantVectorStore(BaseVectorStore):
    """Qdrant-backed vector store. Supports both local Docker and Qdrant Cloud."""

    def __init__(
        self,
        url: str = "http://localhost:6333",
        api_key: str | None = None,
        collection_name: str = "rag_documents",
        vector_dimension: int = 1024,
    ):
        self._client = QdrantClient(url=url, api_key=api_key)
        self._collection = collection_name
        self._dimension = vector_dimension
        self._ensure_collection()

    def _ensure_collection(self):
        try:
            collections = [c.name for c in self._client.get_collections().collections]
            if self._collection not in collections:
                self._client.create_collection(
                    collection_name=self._collection,
                    vectors_config=VectorParams(
                        size=self._dimension,
                        distance=Distance.COSINE,
                    ),
                )
                logger.info(
                    "Qdrant created collection '%s' dim=%d",
                    self._collection,
                    self._dimension,
                )
        except Exception as e:
            logger.exception("Qdrant _ensure_collection failed: %s", e)
            raise

    def add(
        self,
        vectors: list[list[float]],
        documents: list[str],
        metadatas: list[dict[str, Any]],
    ) -> list[str]:
        try:
            ids = [str(uuid.uuid4()) for _ in vectors]
            points = [
                PointStruct(
                    id=point_id,
                    vector=vector,
                    payload={"text": doc, **meta},
                )
                for point_id, vector, doc, meta in zip(ids, vectors, documents, metadatas)
            ]
            self._client.upsert(collection_name=self._collection, points=points)
            logger.info("Qdrant add %d points to '%s'", len(points), self._collection)
            return ids
        except Exception as e:
            logger.exception("Qdrant add failed n=%d: %s", len(vectors), e)
            raise

    def search(
        self,
        query_vector: list[float],
        k: int = 5,
        filters: dict[str, Any] | None = None,
    ) -> list[dict]:
        try:
            qdrant_filter = self._build_filter(filters) if filters else None
            hits = self._client.search(
                collection_name=self._collection,
                query_vector=query_vector,
                query_filter=qdrant_filter,
                limit=k,
            )
            out = [
                {
                    "id": str(hit.id),
                    "text": hit.payload.get("text", ""),
                    "metadata": {k: v for k, v in hit.payload.items() if k != "text"},
                    "score": hit.score,
                }
                for hit in hits
            ]
            logger.info("Qdrant search k=%d returned %d hits", k, len(out))
            return out
        except Exception as e:
            logger.exception("Qdrant search failed: %s", e)
            raise

    def delete_by_document_id(self, document_id: int) -> int:
        try:
            self._client.delete(
                collection_name=self._collection,
                points_selector=FilterSelector(
                    filter=Filter(
                        must=[
                            FieldCondition(
                                key="document_id",
                                match=MatchValue(value=document_id),
                            )
                        ]
                    )
                ),
            )
            logger.info("Qdrant delete_by_document_id doc_id=%d", document_id)
            return 0
        except Exception as e:
            logger.exception("Qdrant delete_by_document_id doc_id=%d failed: %s", document_id, e)
            raise

    def _build_filter(self, filters: dict[str, Any]) -> Filter | None:
        conditions = [
            FieldCondition(key=key, match=MatchValue(value=value))
            for key, value in filters.items()
            if value is not None
        ]
        return Filter(must=conditions) if conditions else None
