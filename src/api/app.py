"""FastAPI application: exposes sources / notes / chat endpoints and serves
the static client app."""
from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from src.api.schemas import ChatIn, ChatOut, NoteIn, NoteOut, SourceOut, SourceUploadIn
from src.api.services import service

app = FastAPI(title="NotebookLM-mini API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/api/sources", response_model=SourceOut)
def create_source(payload: SourceUploadIn):
    return service.add_source(filename=payload.filename, content=payload.content, kind="upload")


@app.get("/api/sources", response_model=list[SourceOut])
def get_sources():
    return service.list_sources()


@app.get("/api/sources/{source_id}", response_model=SourceOut)
def get_source(source_id: str):
    source = service.get_source(source_id)
    if source is None:
        raise HTTPException(status_code=404, detail="Source not found")
    return source


@app.delete("/api/sources/{source_id}")
def delete_source(source_id: str):
    if not service.remove_source(source_id):
        raise HTTPException(status_code=404, detail="Source not found")
    return {"ok": True}


@app.post("/api/notes", response_model=NoteOut)
def create_note(payload: NoteIn):
    return service.add_note(title=payload.title, content=payload.content)


@app.get("/api/notes", response_model=list[NoteOut])
def get_notes():
    return service.list_notes()


@app.delete("/api/notes/{note_id}")
def delete_note(note_id: str):
    if not service.remove_note(note_id):
        raise HTTPException(status_code=404, detail="Note not found")
    return {"ok": True}


@app.post("/api/chat", response_model=ChatOut)
def chat(payload: ChatIn):
    return service.chat(message=payload.message, thread_id=payload.thread_id)


# Mounted last so the /api/* routes above take priority over the catch-all.
app.mount("/", StaticFiles(directory="client", html=True), name="client")
