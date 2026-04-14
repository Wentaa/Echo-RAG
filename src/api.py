"""FastAPI backend exposing query / ingest / document-management endpoints."""
from __future__ import annotations

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

from src.ingest import ingest
from src.query import _collection, query

PROJECT_ROOT = Path(__file__).resolve().parent.parent
FRONTEND_INDEX = PROJECT_ROOT / "src" / "frontend" / "index.html"

app = FastAPI(title="echo-rag")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class QueryRequest(BaseModel):
    question: str


@app.post("/query")
async def post_query(req: QueryRequest):
    if not req.question or not req.question.strip():
        raise HTTPException(status_code=400, detail="question must not be empty")
    try:
        return await query(req.question)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"query failed: {e}")


@app.post("/ingest")
async def post_ingest():
    try:
        return ingest()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"ingest failed: {e}")


@app.get("/documents")
async def list_documents():
    try:
        data = _collection.get(include=["metadatas"])
        metas = data.get("metadatas") or []
        seen: dict[str, dict] = {}
        for meta in metas:
            if not meta:
                continue
            filename = meta.get("filename") or "unknown"
            if filename in seen:
                continue
            seen[filename] = {
                "filename": filename,
                "file_path": meta.get("file_path", ""),
                "ingested_at": meta.get("ingested_at", ""),
            }
        return {"documents": list(seen.values()), "count": len(seen)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"list documents failed: {e}")


@app.delete("/documents/{doc_id}")
async def delete_document(doc_id: str):
    try:
        existing = _collection.get(where={"filename": doc_id}, include=["metadatas"])
        ids = existing.get("ids") or []
        if not ids:
            raise HTTPException(status_code=404, detail=f"document not found: {doc_id}")
        _collection.delete(where={"filename": doc_id})
        return {"deleted": doc_id, "removed_chunks": len(ids)}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"delete failed: {e}")


@app.get("/")
async def index():
    if not FRONTEND_INDEX.exists():
        raise HTTPException(status_code=404, detail="frontend/index.html not found")
    return FileResponse(str(FRONTEND_INDEX), media_type="text/html")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("api:app", host="127.0.0.1", port=8000, reload=False)
