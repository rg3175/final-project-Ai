# NotebookLM · mini

A small, from-scratch clone of the core idea behind Google's [NotebookLM](https://notebooklm.google/):
upload your own documents ("sources"), then chat with an AI agent that answers
grounded in those sources — and can fall back to a live web search when your
sources don't have the answer.

It's built as a learning project around **LangChain** and **LangGraph**: a
tool-calling agent, Retrieval-Augmented Generation (RAG) with semantic search,
conversation memory via a checkpointer, and an autonomous web-search tool.

## What it does

- **Chat with your sources.** Paste in text (from files, notes, articles,
  anything) as a *source*. The agent chunks it, embeds it, and indexes it in
  an in-memory vector store.
- **Retrieval-Augmented Generation.** When you ask a question, the agent
  decides on its own whether to search your sources, look up a specific
  source in full, or (if needed) search the web — it's an autonomous agent,
  not a fixed pipeline.
- **Conversation memory.** Each chat thread is checkpointed, so the agent
  remembers earlier turns in the same conversation.
- **Notes.** A simple side panel for jotting down notes as you go, independent
  of the chat.

## Tech stack

| Purpose | Tool |
|---|---|
| Agent framework | [LangChain](https://python.langchain.com/) / [LangGraph](https://langchain-ai.github.io/langgraph/) |
| LLM | Anthropic (Claude) via `langchain-anthropic` |
| Embeddings | Cohere via `langchain-cohere` |
| Vector store | LangChain's `InMemoryVectorStore` |
| Web search tool | [Tavily](https://tavily.com/), a search engine built for AI agents |
| API | FastAPI |
| Package/venv management | [uv](https://docs.astral.sh/uv/) |
| Client | Plain HTML/CSS/JS (no build step) |

## Project structure

```
notebooklm-starter/
├── client/                 # Static web client (served at "/")
│   ├── index.html
│   ├── style.css
│   └── app.js
├── src/
│   ├── api/                 # FastAPI layer
│   │   ├── app.py            # Route definitions
│   │   ├── serve.py          # `uv run notebooklm-serve` entry point
│   │   ├── services.py       # Wires SourceStore, notes, and the chat agent together
│   │   └── schemas.py        # Pydantic request/response models
│   ├── agents/
│   │   └── chat.py           # The agent: model + tools + system prompt + checkpointer
│   ├── core/
│   │   ├── store.py          # SourceStore — corpus + vector index
│   │   └── sources.py        # chunk_source() and format_docs()
│   └── app.py                # Local console script to sanity-check the agent
├── .env.example
├── pyproject.toml
└── README.md
```

## Setup

1. **Install [uv](https://docs.astral.sh/uv/getting-started/installation/)**
   if you don't already have it.

2. **Install dependencies**

   ```bash
   uv sync
   ```

3. **Configure API keys**

   ```bash
   cp .env.example .env
   ```

   Then fill in:

   - `ANTHROPIC_API_KEY` — for the chat model
   - `COHERE_API_KEY` — for embeddings (semantic search over your sources)
   - `TAVILY_API_KEY` — for the web search tool
   - `FIRECRAWL_API_KEY` — optional, only needed if you extend Stage 3 with
     Firecrawl scrape/crawl tools (see *Extending* below)

4. **Run it**

   ```bash
   uv run notebooklm-serve
   ```

   Then open **http://localhost:8000** in your browser.

## Using it

1. Paste some text into the **Sources** panel on the left and give it a name
   (e.g. `intro.md`), then click **Add source**.
2. Ask a question about it in the chat box. The agent will call its
   `search_sources` tool, ground its answer in the retrieved chunks, and tell
   you it did so.
3. Ask something that's *not* in your sources (e.g. "what's the latest
   version of LangChain?"). The agent will fall back to `web_search` instead.
4. Use **Notes** to jot down anything you want to keep, independent of the
   chat history.

You can also sanity-check the agent directly from the terminal, without the
API or UI, with:

```bash
uv run python -m src.app
```

## How the agent decides what to use

The agent is given four tools and a system prompt describing when to reach
for each one:

- `search_sources(query)` — semantic search over your indexed sources.
- `list_sources()` — lists what's currently available.
- `get_source(source_id)` — returns one source's full content.
- `web_search(query)` — a Tavily-powered live web search.

It's a genuine agent loop (built with `create_agent` from LangChain, backed
by LangGraph under the hood): the model decides which tool(s) to call, reads
the results, and can call more tools before answering — it isn't a hardcoded
"always retrieve, then answer" pipeline.

## Extending this project

This repo currently covers sources you paste in as text plus live web
search. Two natural next steps, if you want to go further:

- **Firecrawl search/scrape/crawl tools** — instead of (or alongside)
  Tavily, add tools that search the web, scrape a specific URL, or crawl a
  site, and index the results as sources the same way pasted-in text is
  indexed today.
- **Human-in-the-loop source selection** — using LangGraph/LangChain's
  `HumanInTheLoopMiddleware`, pause the agent after a web search so the user
  picks which results to actually index, instead of the agent deciding on
  its own.

## Notes on library versions

`create_agent` and `HumanInTheLoopMiddleware` are part of LangChain's newer,
still-evolving agent APIs. If `uv sync` pulls a version where the exact
signature differs from what's used in `src/agents/chat.py` (e.g. the system
prompt argument name), check `langchain.agents.create_agent`'s docstring in
your installed version — `src/agents/chat.py` already falls back to
LangGraph's `create_react_agent` if `create_agent` isn't importable.
