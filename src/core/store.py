"""In-memory store for uploaded/scraped sources and their vector index."""
from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Literal

from langchain_cohere import CohereEmbeddings
from langchain_core.vectorstores import InMemoryVectorStore

from src.core.sources import chunk_source


@dataclass
class Source:
    id: str
    filename: str
    content: str
    kind: Literal["upload", "web"] = "upload"
    url: str | None = None
    created_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    chunk_ids: list[str] = field(default_factory=list)

    def to_public_dict(self) -> dict:
        """Serializable view that omits the (potentially large) raw content."""
        return {
            "id": self.id,
            "filename": self.filename,
            "kind": self.kind,
            "url": self.url,
            "created_at": self.created_at,
            "chunk_count": len(self.chunk_ids),
        }


class SourceStore:
    """Holds every Source the user has added, plus a semantic index over them."""

    def __init__(self, embedding_model: str = "embed-english-v3.0") -> None:
        self.sources: dict[str, Source] = {}
        self.vector_store = InMemoryVectorStore(
            embedding=CohereEmbeddings(model=embedding_model)
        )

    def add(
        self,
        filename: str,
        content: str,
        kind: Literal["upload", "web"] = "upload",
        url: str | None = None,
    ) -> Source:
        """Chunk, embed and index a new source, then keep track of it."""
        source_id = str(uuid.uuid4())
        source = Source(id=source_id, filename=filename, content=content, kind=kind, url=url)

        docs = chunk_source(source_id=source_id, filename=filename, content=content)
        chunk_ids = self.vector_store.add_documents(docs)

        source.chunk_ids = chunk_ids
        self.sources[source_id] = source
        return source

    def remove(self, source_id: str) -> bool:
        """Remove a source and all of its chunks from the vector index."""
        source = self.sources.pop(source_id, None)
        if source is None:
            return False
        if source.chunk_ids:
            self.vector_store.delete(ids=source.chunk_ids)
        return True

    def search(self, query: str, k: int = 4):
        """Semantic search across every indexed chunk from every source."""
        return self.vector_store.similarity_search(query, k=k)

    def list(self) -> list[Source]:
        return list(self.sources.values())

    def get(self, source_id: str) -> Source | None:
        return self.sources.get(source_id)
