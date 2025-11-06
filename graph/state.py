from __future__ import annotations

from typing import Literal, TypedDict, List, Optional


Route = Literal["pdf", "web"]


class AgentState(TypedDict, total=False):
    """Shared state passed between LangGraph nodes.

    Keep keys simple and explicit so each node reads/writes only what's needed.
    """

    # Input and routing
    user_input: str
    route: Route | None
    pdf_path: str | None

    # Temp storage
    temp_dir: str | None
    readme_path: str | None

    # Collected context
    pdf_text: str | None
    web_results: List[dict] | None  # e.g., {"url": str, "title": str | None, "snippet": str}

    # Output
    answer: str | None

    # Diagnostics
    errors: List[str]


def initial_state(user_input: str) -> AgentState:
    """Create a fresh state for a single run."""
    return {
        "user_input": user_input,
        "route": None,
        "pdf_path": None,
        "temp_dir": None,
        "readme_path": None,
        "pdf_text": None,
        "web_results": None,
        "answer": None,
        "errors": [],
    }
