"""The chat agent: an Anthropic model wired up with RAG tools over the
user's own sources, a Tavily web-search tool, a system prompt telling it
when to use each, and a checkpointer so conversations have memory.
"""
from __future__ import annotations

from pydantic import BaseModel

from langchain_anthropic import ChatAnthropic
from langchain_core.tools import tool
from langchain_tavily import TavilySearch
from langgraph.checkpoint.memory import InMemorySaver

try:
    # LangChain's unified, model-agnostic agent constructor.
    from langchain.agents import create_agent
except ImportError:  # pragma: no cover - older langchain versions
    # Falls back to the LangGraph prebuilt ReAct-style agent, which has the
    # same shape (model + tools + checkpointer -> a runnable graph).
    from langgraph.prebuilt import create_react_agent as create_agent

from src.core.sources import format_docs
from src.core.store import SourceStore

SYSTEM_PROMPT = """You are the assistant inside a NotebookLM-style app.
The user has uploaded documents ("sources") that are indexed for semantic search.

How to decide what to use:
- If the question could plausibly be answered from the user's own sources, ALWAYS
  call `search_sources` first and ground your answer in what it returns.
- Use `list_sources` when the user asks what sources are available, or before
  deciding what to search for.
- Use `get_source` when the user references one specific source by name or id and
  wants its full content rather than a short snippet.
- Use `web_search` only when the sources don't contain the answer, the user
  explicitly asks for external / current information, or there are no sources
  at all yet.
- Never invent a source name or a fact; only state things returned by a tool call
  or things you are certain of.
- Briefly tell the user whether your answer came from their sources, the web, or
  general knowledge.
- Keep answers concise and well-structured.
"""


class Answer(BaseModel):
    content: str
    thread_id: str


def make_tools_(store: SourceStore):
    """Build the RAG tools, bound to a specific SourceStore instance."""

    @tool
    def search_sources(query: str) -> str:
        """Semantically search the user's uploaded sources and return the most
        relevant chunks, each labeled with its originating source name.
        Call this before answering any question that could be grounded in the
        user's own documents."""
        docs = store.search(query)
        if not docs:
            return "No relevant chunks were found in the user's sources."
        return format_docs(docs)

    @tool
    def list_sources() -> str:
        """Return the list of sources (id, filename, kind, when added)
        currently available in the user's notebook."""
        sources = store.list()
        if not sources:
            return "The user hasn't added any sources yet."
        lines = [
            f"- id={s.id} | {s.filename} | kind={s.kind} | added={s.created_at}"
            for s in sources
        ]
        return "\n".join(lines)

    @tool
    def get_source(source_id: str) -> str:
        """Return the full raw content of one source given its id. Use this
        when the user asks about a specific source in detail, not just a
        relevant snippet."""
        source = store.get(source_id)
        if source is None:
            return f"No source found with id={source_id}."
        return f"({source.filename})\n\n{source.content}"

    return [search_sources, list_sources, get_source]


def _web_search_tool() -> TavilySearch:
    """Tavily-backed web search tool (Stage 3: web sources)."""
    return TavilySearch(max_results=5, name="web_search")


def build_agent(store: SourceStore, model: str = "claude-sonnet-4-5"):
    """Construct the chat agent: model + tools + system prompt + checkpointer.

    The checkpointer gives the agent conversation memory: calling it again
    with the same `thread_id` continues the same conversation.
    """
    tools = make_tools_(store) + [_web_search_tool()]
    llm = ChatAnthropic(model=model, temperature=0)
    checkpointer = InMemorySaver()

    agent = create_agent(
        model=llm,
        tools=tools,
        system_prompt=SYSTEM_PROMPT,
        checkpointer=checkpointer,
    )
    return agent


def ask(agent, thread_id: str, message: str) -> Answer:
    """Send one user message to the agent and return its final answer."""
    config = {"configurable": {"thread_id": thread_id}}
    result = agent.invoke(
        {"messages": [{"role": "user", "content": message}]},
        config=config,
    )
    final_message = result["messages"][-1]
    content = getattr(final_message, "content", str(final_message))
    return Answer(content=content, thread_id=thread_id)
