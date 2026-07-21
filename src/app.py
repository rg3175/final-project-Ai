"""Quick local sanity-check for the chat agent — no API or UI required.

Run with:
    uv run python -m src.app
"""
from __future__ import annotations

import uuid

from dotenv import load_dotenv

load_dotenv()

from src.agents.chat import ask, build_agent
from src.core.store import SourceStore


def main() -> None:
    store = SourceStore()
    agent = build_agent(store)
    thread_id = str(uuid.uuid4())

    print("NotebookLM-mini — local chat test. Type 'exit' to quit.\n")
    while True:
        message = input("You: ").strip()
        if message.lower() in {"exit", "quit"}:
            break
        answer = ask(agent, thread_id=thread_id, message=message)
        print(f"Agent: {answer.content}\n")


if __name__ == "__main__":
    main()
