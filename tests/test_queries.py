"""Smoke test: run a real query against the ingested knowledge base."""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from query import query  # noqa: E402


async def main() -> None:
    question = "我的知识库里关于产品设计有什么内容？"
    result = await query(question)

    print("=" * 60)
    print(f"Q: {question}")
    print("=" * 60)
    print("Answer:")
    print(result["answer"])
    print()
    print("Sources:")
    for i, src in enumerate(result["sources"], 1):
        print(f"  [{i}] {src['filename']}")
        print(f"      {src['excerpt']}")


if __name__ == "__main__":
    asyncio.run(main())
