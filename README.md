<a id="top"></a>

[English](#english) | [中文](#chinese)

[Echo-RAG Product Requirements Document](./docs/Echo-RAG-PRD.md)

---

<a id="english"></a>

# Echo-RAG

## Overview

We always spend a lot of time collecting and organizing resources, only to let them gather dust in folders never to be seen again. Echo-RAG brings these resources back to life: when you have a question, the answer may already exist in something past-you once collected, you just forgot it was there.

## Features

- 📚 **Local knowledge base** — drop your articles, notes, PRDs and transcripts into `documents/`, run one command, done.
- 🔍 **Semantic search over your own writing** — BGE-M3 embeddings find what you meant, not just what you typed.
- 🤖 **Grounded answers with citations** — Claude synthesizes answers strictly from retrieved chunks and shows you the source.
- 🖥️ **Chat UI + API + MCP** — use it from a browser, from your own code, or directly from Claude Desktop.
- 🔐 **Runs locally** — your documents never leave your machine; only the final prompt goes to the Claude API.

## Architecture

![Echo-RAG architecture](./figma/pkb-architecture-En.png)

## Tech Stack

| Layer | Choice |
| --- | --- |
| RAG framework | LlamaIndex (`llama-index-core`) |
| Vector store | ChromaDB (local, persistent) |
| Embedding model | BGE-M3 (`BAAI/bge-m3`, runs locally, no API key) |
| LLM | Anthropic Claude (`claude-sonnet-4-5`) |
| Backend | FastAPI + uvicorn |
| Frontend | Vanilla HTML + JS (no framework) |
| MCP | MCP Python SDK |

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure your API key
echo ANTHROPIC_API_KEY=sk-ant-... > .env

# 3. Drop your documents into the right subfolder
#    documents/papers/   — academic papers (pdf)
#    documents/notes/    — personal notes (md, txt)
#    documents/articles/ — articles and blog posts
#    documents/prds/     — product requirement docs

# 4. Ingest
python src/ingest.py

# 5. Start the server (or double-click start.bat on Windows)
uvicorn src.api:app --port 8000 --app-dir .

# 6. Open http://127.0.0.1:8000
```

## MCP Setup

Add Echo-RAG as an MCP server in Claude Desktop's config file (`%APPDATA%\Claude\claude_desktop_config.json` on Windows, `~/Library/Application Support/Claude/claude_desktop_config.json` on macOS):

```json
{
  "mcpServers": {
    "echo-rag": {
      "command": "python",
      "args": ["C:/Users/you/echo-rag/src/mcp_server.py"]
    }
  }
}
```

Make sure the FastAPI backend is running first (`uvicorn src.api:app --port 8000 --app-dir .`), since the MCP server is a thin HTTP proxy over it. Once connected, Claude Desktop can call `search_knowledge_base` and `list_documents` against your personal library.

## More

📄 [Echo-RAG Product Requirements Document](./docs/Echo-RAG-PRD.md)

[↑ Back to top](#top)

---

<a id="chinese"></a>

# Echo-RAG

## 项目简介

我们总会花大量时间收集和整理各种资料，最后却让它们躺在文件夹里积灰，再也没打开过。Echo-RAG 让这些资料重新活起来：当你有一个问题时，答案也许早就存在于过去的你收藏过的某份资料里，只是你忘了它的存在。

## 功能特性

- 📚 **本地知识库** —— 把文章、笔记、PRD、视频文字稿放进 `documents/`，一条命令完成摄入。
- 🔍 **面向个人写作的语义检索** —— BGE-M3 Embedding 理解你想表达的意思，而不仅仅是字面匹配。
- 🤖 **带引用的可信回答** —— Claude 严格基于检索到的片段生成回答，并标注来源文件。
- 🖥️ **Chat UI + API + MCP 三种接入** —— 可以在浏览器里用，也可以接进自己的代码，或者直接在 Claude Desktop 里调用。
- 🔐 **纯本地运行** —— 文档不离开你的电脑，只有最终 Prompt 会发给 Claude API。

## 架构

![Echo-RAG 架构](./figma/pkb-architecture.png)

## 技术栈

| 层级 | 选型 |
| --- | --- |
| RAG 框架 | LlamaIndex（`llama-index-core`） |
| 向量数据库 | ChromaDB（本地持久化） |
| Embedding 模型 | BGE-M3（`BAAI/bge-m3`，本地运行，无需 API Key） |
| LLM | Anthropic Claude（`claude-sonnet-4-5`） |
| 后端 | FastAPI + uvicorn |
| 前端 | 原生 HTML + JS（无框架） |
| MCP | MCP Python SDK |

## 快速开始

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 配置 API Key
echo ANTHROPIC_API_KEY=sk-ant-... > .env

# 3. 把文档放进对应子文件夹
#    documents/papers/   —— 学术论文（pdf）
#    documents/notes/    —— 个人笔记（md / txt）
#    documents/articles/ —— 文章、博客
#    documents/prds/     —— 产品需求文档

# 4. 摄入
python src/ingest.py

# 5. 启动服务（Windows 下也可以双击 start.bat）
uvicorn src.api:app --port 8000 --app-dir .

# 6. 打开 http://127.0.0.1:8000
```

## MCP 配置

在 Claude Desktop 的配置文件里把 Echo-RAG 注册为 MCP Server（Windows 路径：`%APPDATA%\Claude\claude_desktop_config.json`；macOS 路径：`~/Library/Application Support/Claude/claude_desktop_config.json`）：

```json
{
  "mcpServers": {
    "echo-rag": {
      "command": "python",
      "args": ["C:/Users/you/echo-rag/src/mcp_server.py"]
    }
  }
}
```

注意 MCP Server 本身只是一个对本地 FastAPI 的 HTTP 代理，所以使用前请先把后端跑起来（`uvicorn src.api:app --port 8000 --app-dir .`）。连接成功后，你就可以在 Claude Desktop 里调用 `search_knowledge_base` 和 `list_documents` 查询自己的知识库。

## 更多

📄 [Echo-RAG 产品需求文档](./docs/Echo-RAG-PRD.md)

[↑ 回到顶部](#top)
