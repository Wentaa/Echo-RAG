"""Ingestion pipeline: load documents/ → chunk → embed → persist to ChromaDB."""
from __future__ import annotations

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from datetime import datetime
from pathlib import Path

import chromadb
from dotenv import load_dotenv
from llama_index.core import SimpleDirectoryReader, StorageContext, VectorStoreIndex
from llama_index.core.node_parser import SentenceSplitter
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.vector_stores.chroma import ChromaVectorStore

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DOCUMENTS_DIR = PROJECT_ROOT / "documents"
STORAGE_DIR = PROJECT_ROOT / "storage"
COLLECTION_NAME = "echo_rag"

CHUNK_SIZE = 512
CHUNK_OVERLAP = 50
SUPPORTED_EXTS = [".txt", ".md", ".pdf", ".docx"]

EMBED_MODEL = HuggingFaceEmbedding(model_name="BAAI/bge-m3")


def _get_collection():
    STORAGE_DIR.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(STORAGE_DIR))
    return client.get_or_create_collection(name=COLLECTION_NAME)


def _delete_existing_chunks(collection, file_paths: list[str]) -> None:
    """Remove prior chunks for the given file paths so re-ingestion replaces them."""
    for fp in file_paths:
        try:
            collection.delete(where={"file_path": fp})
        except Exception as e:
            print(f"[warn] failed to delete old chunks for {fp}: {e}")


def ingest() -> dict:
    if not DOCUMENTS_DIR.exists():
        DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)
        return {"ingested_files": 0, "chunks": 0, "message": "documents/ was empty"}

    reader = SimpleDirectoryReader(
        input_dir=str(DOCUMENTS_DIR),
        required_exts=SUPPORTED_EXTS,
        recursive=True,
        filename_as_id=True,
    )
    documents = reader.load_data()
    if not documents:
        return {"ingested_files": 0, "chunks": 0, "message": "no supported documents found"}

    ingested_at = datetime.utcnow().isoformat()
    seen_paths: set[str] = set()
    for doc in documents:
        file_path = doc.metadata.get("file_path") or ""
        filename = doc.metadata.get("file_name") or os.path.basename(file_path)
        doc.metadata = {
            "filename": filename,
            "file_path": file_path,
            "ingested_at": ingested_at,
        }
        doc.excluded_llm_metadata_keys = ["file_path", "ingested_at"]
        doc.excluded_embed_metadata_keys = ["file_path", "ingested_at", "filename"]
        seen_paths.add(file_path)

    collection = _get_collection()
    _delete_existing_chunks(collection, list(seen_paths))

    vector_store = ChromaVectorStore(chroma_collection=collection)
    storage_context = StorageContext.from_defaults(vector_store=vector_store)
    splitter = SentenceSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)

    index = VectorStoreIndex.from_documents(
        documents,
        storage_context=storage_context,
        embed_model=EMBED_MODEL,
        transformations=[splitter],
        show_progress=True,
    )

    return {
        "ingested_files": len(seen_paths),
        "chunks": collection.count(),
        "message": "ok",
    }


if __name__ == "__main__":
    result = ingest()
    print(result)
