from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class DocumentCreate(BaseModel):
    content: str
    title: Optional[str] = None
    source: Optional[str] = None
    category: Optional[str] = None


class DocumentResponse(BaseModel):
    id: int
    title: Optional[str] = None
    source: Optional[str] = None
    category: Optional[str] = None
    url: Optional[str] = None
    content_preview: Optional[str] = None
    chunk_count: Optional[int] = 0
    status: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class QueryRequest(BaseModel):
    query: str
    category: Optional[str] = None
    title: Optional[str] = None
    source: Optional[str] = None
    k: int = 5


class SourceChunk(BaseModel):
    text: str
    metadata: dict
    score: float


class RAGResponse(BaseModel):
    answer: str
    sources: list[SourceChunk]


class SearchResponse(BaseModel):
    chunks: list[SourceChunk]
