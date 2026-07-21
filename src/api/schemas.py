from __future__ import annotations

from pydantic import BaseModel


class SourceOut(BaseModel):
    id: str
    filename: str
    kind: str
    url: str | None = None
    created_at: str
    chunk_count: int


class SourceUploadIn(BaseModel):
    filename: str
    content: str


class SourceUrlIn(BaseModel):
    url: str


class NoteIn(BaseModel):
    title: str
    content: str


class NoteOut(BaseModel):
    id: str
    title: str
    content: str
    created_at: str


class ChatIn(BaseModel):
    message: str
    thread_id: str | None = None


class ChatOut(BaseModel):
    content: str
    thread_id: str
