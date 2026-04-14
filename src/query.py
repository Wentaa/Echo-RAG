"""Query pipeline: embed question → retrieve from ChromaDB → Claude generates answer."""
from __future__ import annotations

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from pathlib import Path

import chromadb
from anthropic import AsyncAnthropic
from dotenv import load_dotenv
from llama_index.embeddings.huggingface import HuggingFaceEmbedding

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parent.parent
STORAGE_DIR = PROJECT_ROOT / "storage"
COLLECTION_NAME = "echo_rag"

TOP_K = 5
CLAUDE_MODEL = "claude-sonnet-4-5"
MAX_TOKENS = 1024
EXCERPT_LEN = 200

SYSTEM_PROMPT = (
    "你是一个基于用户个人知识库的问答助手。"
    "请严格根据下面提供的「检索片段」回答用户问题，不要编造知识库之外的信息。"
    "如果检索片段中没有足够信息，请直接说明「知识库中没有相关内容」。"
    "回答时使用简洁清晰的中文，必要时引用片段中的原文。"
)

EMBED_MODEL = HuggingFaceEmbedding(model_name="BAAI/bge-m3")

_chroma_client = chromadb.PersistentClient(path=str(STORAGE_DIR))
_collection = _chroma_client.get_or_create_collection(name=COLLECTION_NAME)

_anthropic_client = AsyncAnthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))


def _retrieve(question: str, top_k: int = TOP_K) -> list[dict]:
    query_vec = EMBED_MODEL.get_query_embedding(question)
    result = _collection.query(
        query_embeddings=[query_vec],
        n_results=top_k,
        include=["documents", "metadatas"],
    )
    docs = (result.get("documents") or [[]])[0]
    metas = (result.get("metadatas") or [[]])[0]
    chunks: list[dict] = []
    for text, meta in zip(docs, metas):
        meta = meta or {}
        chunks.append(
            {
                "text": text or "",
                "filename": meta.get("filename") or meta.get("file_name") or "unknown",
                "file_path": meta.get("file_path") or "",
            }
        )
    return chunks


def _build_user_prompt(question: str, chunks: list[dict]) -> str:
    if not chunks:
        return f"检索片段：（无）\n\n用户问题：{question}"
    blocks = []
    for i, c in enumerate(chunks, 1):
        blocks.append(f"[片段{i}] 来源：{c['filename']}\n{c['text']}")
    joined = "\n\n".join(blocks)
    return f"检索片段：\n{joined}\n\n用户问题：{question}"


def _excerpt(text: str, n: int = EXCERPT_LEN) -> str:
    text = (text or "").strip().replace("\n", " ")
    return text if len(text) <= n else text[:n] + "..."


async def query(question: str) -> dict:
    chunks = _retrieve(question)

    if not chunks:
        return {
            "answer": "知识库中没有相关内容。",
            "sources": [],
        }

    user_prompt = _build_user_prompt(question, chunks)
    response = await _anthropic_client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=MAX_TOKENS,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_prompt}],
    )
    answer = "".join(
        block.text for block in response.content if getattr(block, "type", None) == "text"
    ).strip()

    sources = [
        {"filename": c["filename"], "excerpt": _excerpt(c["text"])} for c in chunks
    ]
    return {"answer": answer, "sources": sources}


if __name__ == "__main__":
    import asyncio
    import sys

    q = " ".join(sys.argv[1:]) or "测试问题"
    print(asyncio.run(query(q)))
