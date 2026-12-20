"""app/tools/duckduckgo_search.py — Free open-web search using DuckDuckGo (ddgs)."""

import asyncio
from typing import Any

from ddgs import DDGS

from app.logging_config import get_logger

logger = get_logger(__name__)


def _run_ddgs_text(query: str, max_results: int) -> list[dict[str, Any]]:
    with DDGS() as ddgs:
        raw_results = ddgs.text(query, max_results=max_results)
        return [
            {
                "title": r.get("title"),
                "url": r.get("href"),
                "content": r.get("body"),
            }
            for r in raw_results
        ]


async def search_via_duckduckgo(query: str, max_results: int = 5) -> list[dict[str, Any]]:
    """Performs a free, keyless open-web search using DuckDuckGo without blocking the event loop."""
    try:
        return await asyncio.to_thread(_run_ddgs_text, query, max_results)
    except Exception as e:
        logger.exception("duckduckgo_search_failed", error=str(e))
        return []
