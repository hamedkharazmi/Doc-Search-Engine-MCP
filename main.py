from fastmcp import FastMCP
from mcp.server.fastmcp import Context
from web_reader import fetch_markdown
import asyncio
from typing import List, Dict, Any, Optional

from search import build_index_from_zips, search_index

mcp = FastMCP("Demo 🚀")


@mcp.tool
async def add(a: int, b: int, ctx: Context) -> int:
    """Add two numbers"""
    # await asyncio.sleep(10)
    return a + b


@mcp.tool
async def fetch_page_markdown(url: str, ctx: Context) -> str:
    """Download the page at `url` and return its Markdown rendering.

    This uses Jina's reader via `https://r.jina.ai/` to fetch a Markdown
    representation of the page. Example input: `https://example.com` or
    `example.com`.
    """
    return fetch_markdown(url)


# --- Search tool -------------------------------------------------
# Module-level index cache so we don't rebuild on every request.
_index = None
_docs = None
_index_lock = asyncio.Lock()


async def _ensure_index():
    """Ensure the search index is built and cached (runs in a thread)."""
    global _index, _docs
    if _index is None:
        async with _index_lock:
            if _index is None:
                # build_index_from_zips is blocking; run in thread
                _index, _docs = await asyncio.to_thread(build_index_from_zips)
    return _index, _docs


async def _search_docs_impl(query: str, k: int = 5, ctx: Optional[Context] = None) -> List[Dict[str, Any]]:
    """Internal coroutine to perform the search and return normalized results."""
    index, docs = await _ensure_index()
    if index is None:
        return []
    # search_index is CPU-bound; run in a thread
    results = await asyncio.to_thread(search_index, index, query, k)

    out: List[Dict[str, Any]] = []
    for r in results:
        filename = r.get("filename") or r.get("doc", {}).get("filename") or r.get("payload", {}).get("filename")
        content = r.get("content") or r.get("doc", {}).get("content") or r.get("payload", {}).get("content")
        score = r.get("score") or r.get("distance") or r.get("sim") or None
        out.append({"filename": filename, "content": content, "score": score})

    return out


@mcp.tool
async def search_docs(query: str, k: int = 5, ctx: Optional[Context] = None):
    """MCP-exposed tool wrapper around `_search_docs_impl`."""
    return await _search_docs_impl(query, k, ctx)


if __name__ == "__main__":
    print("starting server")
    mcp.run(transport="stdio")