from __future__ import annotations

import os
import re
import shlex
from pathlib import Path
from typing import Iterable

from .state import AgentState


PDF_EXT = ".pdf"


def _tokenize_user_input(user_input: str) -> Iterable[str]:
    """Split the user input into tokens preserving quoted paths on Windows.

    We use shlex with posix=False so that quoted Windows paths with spaces are kept
    together (e.g., "C:\\My Docs\\file name.pdf").
    """
    try:
        return shlex.split(user_input, posix=False)
    except ValueError:
        # Fallback: naive whitespace split if shlex fails on odd input
        return user_input.split()


def _looks_like_pdf_path(token: str) -> bool:
    # Remove surrounding quotes or trailing punctuation like .,?!
    cleaned = token.strip().strip("'\" ").rstrip(".,;:!?")
    return cleaned.lower().endswith(PDF_EXT)


def _resolve_existing_pdf(token: str) -> Path | None:
    # Normalize token (strip quotes/punct) and resolve to Path
    cleaned = token.strip().strip("'\" ").rstrip(".,;:!?")
    if not cleaned:
        return None
    p = Path(cleaned).expanduser()
    # If it's a Windows-style path like C:\..., Path handles it. For relative
    # paths, existence is checked against current working directory.
    try:
        return p if p.exists() and p.is_file() else None
    except OSError:
        return None


def router(state: AgentState) -> AgentState:
    """Router node: decide between 'pdf' and 'web' based on user_input.

    - If the user input contains a valid, existing *.pdf path -> route = 'pdf'.
    - Otherwise -> route = 'web'.
    - If multiple PDFs appear, pick the first that exists and record a note.
    """
    user_input = state.get("user_input", "") or ""
    errors = state.get("errors", [])

    tokens = list(_tokenize_user_input(user_input))
    pdf_candidates = [t for t in tokens if _looks_like_pdf_path(t)]

    chosen: Path | None = None
    for t in pdf_candidates:
        p = _resolve_existing_pdf(t)
        if p is not None:
            chosen = p
            break

    if chosen is not None:
        # Note if we ignored additional PDF-like tokens
        if len(pdf_candidates) > 1:
            errors.append(
                f"Multiple PDF-like tokens detected; using first existing: {chosen.name}"
            )
        state["route"] = "pdf"
        state["pdf_path"] = str(chosen)
    else:
        state["route"] = "web"
        state["pdf_path"] = None

    state["errors"] = errors
    return state
