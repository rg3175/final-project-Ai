"""Entry point: `uv run notebooklm-serve` launches the API and static client."""
from __future__ import annotations

import uvicorn
from dotenv import load_dotenv

load_dotenv()


def main() -> None:
    uvicorn.run("src.api.app:app", host="0.0.0.0", port=8000, reload=True)


if __name__ == "__main__":
    main()
