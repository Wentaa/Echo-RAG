# CLAUDE.md

## 项目简介
本地RAG个人知识库问答系统，用户将自己积累的文章、笔记、PRD、视频文字稿等文档放入指定文件夹，运行摄入脚本后即可通过自然语言提问检索并生成回答。提供Web UI和MCP Server两种接入方式。

## 技术栈
- RAG框架：LlamaIndex（llama-index-core）
- 向量数据库：ChromaDB（本地持久化）
- Embedding模型：BGE-M3（BAAI/bge-m3，本地运行，无需API Key）
- LLM：Anthropic Claude（claude-sonnet-4-5）
- 后端：FastAPI + uvicorn
- 前端：原生HTML + JS
- MCP：MCP Python SDK

## 目录结构
```
echo-rag/
├── CLAUDE.md
├── README.md
├── requirements.txt
├── .env                        # ANTHROPIC_API_KEY
├── documents/                  # 用户将文档放入此处
│   ├── papers/
│   ├── notes/
│   ├── articles/
│   └── prds/
├── storage/                    # ChromaDB持久化存储，勿手动修改
├── figma/                      # Figma相关资源
├── src/
│   ├── ingest.py               # 摄入pipeline
│   ├── query.py                # 查询pipeline
│   ├── api.py                  # FastAPI后端
│   ├── mcp_server.py           # MCP Server
│   └── frontend/
│       └── index.html
└── tests/
    └── test_queries.py
```

## 数据流

### 摄入（离线，手动触发）
用户将文档放入documents/ → SimpleDirectoryReader加载
→ 切片（chunk_size=512, overlap=50）
→ BGE-M3 Embedding
→ 写入ChromaDB（附metadata：filename、file_path、ingested_at）

### 查询（实时，每次提问触发）
用户提问 → BGE-M3将问题向量化
→ ChromaDB相似度检索（top_k=5）
→ 拼装Prompt（系统提示 + 检索结果 + 用户问题）
→ Claude API生成回答
→ 返回答案 + 来源标注（filename + excerpt）

### MCP调用
Claude Desktop调用search_knowledge_base(query) → 走查询pipeline → 返回chunks + sources

## API端点
- `POST /query` — 接收问题，返回答案+来源
- `POST /ingest` — 触发摄入pipeline
- `GET /documents` — 列出所有已摄入文档
- `DELETE /documents/{doc_id}` — 从向量库删除指定文档
- `GET /` — 返回index.html

## MCP工具
- `search_knowledge_base(query: str)` — 检索相关chunks，返回内容+来源
- `list_documents()` — 返回所有已摄入文档列表

## 代码规范
- 所有异步函数用async/await
- query.py返回格式统一：`{"answer": str, "sources": [{"filename": str, "excerpt": str}]}`
- 环境变量统一从.env读取，用python-dotenv
- Embedding模型实例在模块级别初始化，不要在每次查询时重新加载
- 前端只用原生fetch()调用API，不引入任何JS框架

## 命名习惯
- 文件名：snake_case
- 函数名：snake_case
- 变量名：snake_case
- 常量：UPPER_SNAKE_CASE

## 注意事项
- .env不提交git，记得加.gitignore
- storage/目录不提交git
- BGE-M3首次运行会下载约570MB模型，需要VPN（国内环境）
- Claude API调用需要VPN（国内环境）
- 重新摄入某文档前，先删除该文档的旧chunks，再写入新chunks
- 不要在ingest.py之外直接操作ChromaDB
