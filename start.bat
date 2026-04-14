@echo off
cd C:\Users\wenta\echo-rag
uvicorn src.api:app --port 8000 --app-dir .
