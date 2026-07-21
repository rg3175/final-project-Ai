"""Utilities for turning raw source content into indexable chunks, and
back into a string the LLM can read.
"""
from __future__ import annotations

from typing import Iterable

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

DEFAULT_CHUNK_SIZE = 1000
DEFAULT_CHUNK_OVERLAP = 150


def chunk_source(
    source_id: str,
    filename: str,
    content: str,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> list[Document]:
    """Split a source's raw text into overlapping chunks.

    Each returned ``Document`` carries metadata pointing back to the source
    it came from (``source_id`` + ``source``), so any chunk retrieved later
    by semantic search can always be traced to its origin.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )
    chunks = splitter.split_text(content)
    return [
        Document(
            page_content=chunk,
            metadata={
                "source_id": source_id,
                "source": filename or "unknown",
                "chunk_index": i,
            },
        )
        for i, chunk in enumerate(chunks)
    ]


def format_docs(docs: Iterable[Document]) -> str:
    """Render retrieved Documents as a numbered, LLM-friendly string.

    Example output::

        [1] (source: intro.md)
        LangChain is a framework for building applications powered by language models.

        [2] (source: rag_basics.pdf)
        Retrieval-Augmented Generation (RAG) combines document retrieval with LLM generation.

        [3] (source: unknown)
        Vector stores enable semantic search over embedded document chunks.
    """
    blocks = []
    for i, doc in enumerate(docs, start=1):
        source_name = doc.metadata.get("source", "unknown")
        blocks.append(f"[{i}] (source: {source_name})\n{doc.page_content}")
    return "\n\n".join(blocks)
