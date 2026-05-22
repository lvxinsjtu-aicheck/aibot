import os
from typing import Any, Dict, List, Optional

import httpx
from mcp.server.fastmcp import FastMCP

SEARXNG_URL = os.getenv("SEARXNG_URL", "http://localhost:8080").rstrip("/")
SEARXNG_TIMEOUT = float(os.getenv("SEARXNG_TIMEOUT", "10"))

mcp = FastMCP("searxng-mcp")


def _build_params(
    query: str,
    categories: Optional[List[str]],
    language: Optional[str],
    safesearch: Optional[int],
    time_range: Optional[str],
) -> Dict[str, Any]:
    params: Dict[str, Any] = {"q": query, "format": "json"}
    if categories:
        params["categories"] = ",".join(categories)
    if language:
        params["language"] = language
    if safesearch is not None:
        params["safesearch"] = safesearch
    if time_range:
        params["time_range"] = time_range
    return params


@mcp.tool()
async def search(
    query: str,
    categories: Optional[List[str]] = None,
    language: Optional[str] = None,
    safesearch: Optional[int] = None,
    time_range: Optional[str] = None,
    limit: int = 5,
) -> Dict[str, Any]:
    """Search via SearXNG and return normalized results."""
    params = _build_params(query, categories, language, safesearch, time_range)
    async with httpx.AsyncClient(timeout=SEARXNG_TIMEOUT) as client:
        response = await client.get(f"{SEARXNG_URL}/search", params=params)
        response.raise_for_status()
        payload = response.json()

    raw_results = payload.get("results", [])
    normalized: List[Dict[str, Any]] = []
    for item in raw_results[: max(1, limit)]:
        normalized.append(
            {
                "title": item.get("title"),
                "url": item.get("url"),
                "content": item.get("content"),
                "source": item.get("source"),
                "engine": item.get("engine"),
                "score": item.get("score"),
                "publishedDate": item.get("publishedDate"),
            }
        )

    return {"query": query, "count": len(normalized), "results": normalized}


@mcp.tool()
async def health() -> Dict[str, Any]:
    """Simple health check to verify SearXNG connectivity."""
    async with httpx.AsyncClient(timeout=SEARXNG_TIMEOUT) as client:
        response = await client.get(f"{SEARXNG_URL}/healthz")
        status = "ok" if response.status_code == 200 else "degraded"
    return {"status": status, "searxng_url": SEARXNG_URL}


if __name__ == "__main__":
    mcp.run()
