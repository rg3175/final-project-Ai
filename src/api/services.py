"""Service layer: wires the SourceStore, notes storage, and chat agent
together. Notebooks are kept in a single process-wide instance so the chat
agent's checkpointer can maintain conversation memory across requests.
"""
from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone

from src.agents.chat import ask, build_agent
from src.api.schemas import ChatOut, NoteOut, SourceOut
from src.core.store import SourceStore


@dataclass
class Note:
    id: str
    title: str
    content: str
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class NotebookService:
    def __init__(self) -> None:
        self.store = SourceStore()
        self.notes: dict[str, Note] = {}
        self._agent = build_agent(self.store)

    # ---- Sources ----
    def add_source(
        self, filename: str, content: str, kind: str = "upload", url: str | None = None
    ) -> SourceOut:
        source = self.store.add(filename=filename, content=content, kind=kind, url=url)
        return SourceOut(**source.to_public_dict())

    def list_sources(self) -> list[SourceOut]:
        return [SourceOut(**s.to_public_dict()) for s in self.store.list()]

    def get_source(self, source_id: str) -> SourceOut | None:
        source = self.store.get(source_id)
        return SourceOut(**source.to_public_dict()) if source else None

    def remove_source(self, source_id: str) -> bool:
        return self.store.remove(source_id)

    # ---- Notes ----
    def add_note(self, title: str, content: str) -> NoteOut:
        note = Note(id=str(uuid.uuid4()), title=title, content=content)
        self.notes[note.id] = note
        return NoteOut(id=note.id, title=note.title, content=note.content, created_at=note.created_at)

    def list_notes(self) -> list[NoteOut]:
        return [
            NoteOut(id=n.id, title=n.title, content=n.content, created_at=n.created_at)
            for n in self.notes.values()
        ]

    def remove_note(self, note_id: str) -> bool:
        return self.notes.pop(note_id, None) is not None

    # ---- Chat ----
    def chat(self, message: str, thread_id: str | None) -> ChatOut:
        thread_id = thread_id or str(uuid.uuid4())
        answer = ask(self._agent, thread_id=thread_id, message=message)
        return ChatOut(content=answer.content, thread_id=answer.thread_id)


# Single shared instance used by the API process.
service = NotebookService()
