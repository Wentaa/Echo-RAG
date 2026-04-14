"""MCP Server exposing echo-rag to MCP clients via the local FastAPI backend.

This server does NOT load BGE-M3 or ChromaDB itself. It is a thin HTTP proxy
over the local api.py service, so startup is instant.

PREREQUISITE: the FastAPI backend must already be running, e.g.
    uvicorn src.api:app --host 127.0.0.1 --port 8000
"""
from __future__ import annotations

import httpx
from mcp.server.fastmcp import FastMCP

API_BASE = "http://127.0.0.1:8000"
HTTP_TIMEOUT = 60.0

mcp = FastMCP("echo-rag")


async def _request(method: str, path: str, **kwargs) -> dict:
    url = f"{API_BASE}{path}"
    try:
        async with httpx.AsyncClient(timeout=HTTP_TIMEOUT) as client:
            resp = await client.request(method, url, **kwargs)
            resp.raise_for_status()
            return resp.json()
    except httpx.ConnectError as e:
        raise RuntimeError(
            f"cannot reach echo-rag backend at {API_BASE} — "
            "please start it with `uvicorn src.api:app --host 127.0.0.1 --port 8000`"
        ) from e
    except httpx.HTTPStatusError as e:
        raise RuntimeError(
            f"backend returned {e.response.status_code}: {e.response.text}"
        ) from e


@mcp.tool()
async def search_knowledge_base(query_text: str) -> dict:
    """Search the user's personal knowledge base (articles, notes, PRDs, transcripts) and return a synthesized answer with source citations.

    Call this tool whenever the user asks a question that may be answered by their own saved documents — e.g. "我之前记过关于X的笔记吗", "我的知识库里有没有Y相关的内容", "帮我查一下我写过的关于Z的文章". Prefer this tool over answering from general knowledge when the question references the user's personal materials.

    Args:
        query_text: The natural-language question to search for. Pass the user's question as-is; no need to extract keywords.

    Returns:
        A dict with:
          - answer: a synthesized natural-language answer grounded in retrieved chunks
          - sources: list of {filename, excerpt} objects showing which documents were used
    """
    return await _request("POST", "/query", json={"question": query_text})


@mcp.tool()
async def list_documents() -> dict:
    """List every document that has been ingested into the user's knowledge base.

    Call this tool when the user wants to know what's currently in their knowledge base — e.g. "我的知识库里都有哪些文档", "列一下已经摄入的文件", "知识库里有多少篇文章". Useful before searching, to help the user understand the scope of available content.

    Returns:
        A dict with:
          - documents: list of {filename, file_path, ingested_at} objects, one per unique source file
          - count: total number of unique documents
    """
    return await _request("GET", "/documents")


if __name__ == "__main__":
    mcp.run()
