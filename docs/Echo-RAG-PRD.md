# Echo-RAG

<aside>
<img src="https://www.notion.so/icons/token_gray.svg" alt="https://www.notion.so/icons/token_gray.svg" width="40px" />

**Overview:** 一个本地运行的个人职业知识库问答系统，面向知识密集型职业从业者。我们总是花大量时间收集、整理资讯，却任由它们沉入文件夹再也不见天日——知识明明就在那里，却因为找不到或忙碌而重复学习、重复搜索。Echo-RAG让这些资料真正活起来：当你遇到问题时，或许过去的你早已找到了答案，只是你忘了它就在某个角落。通过自然语言提问，从自己亲手积累的文章、笔记、PRD、视频文字稿中检索并生成回答，同时提供MCP接口供Claude直接调用。当前以AI PM职业知识为初始数据集。

</aside>

### Goals

*What measurable outcomes define success for this tool, and how will we track progress toward them?*

- 导入文档足够简单——新增资料时操作步骤不超过2步，不影响持续维护的意愿
- 问答结果可溯源——每条回答标注来源文档和段落，方便验证和追踪
- 支持多格式文档——txt、md、pdf、docx均可导入，不限制材料类型
- 响应速度可接受——本地环境下单次问答响应在10秒以内
- 系统可长期维护——支持单独更新/删除某篇文档而不需要重建整个向量库；文档分类结构清晰，随知识体系扩展不混乱

### Users

*Who will use this tool, and what do they need to accomplish their work effectively?*

| **Role** | **Primary Needs** |
| --- | --- |
| 知识密集型职业从业者 | 管理快速迭代领域中持续积累的专业资料，通过自然语言快速检索，避免知识沉淀浪费 |

### Problem

*What are the current pain points and inefficiencies that this tool needs to solve?*

职业成长过程中积累的资料散落在本地文件夹、笔记软件、收藏夹等不同位置，存在以下问题：

- **检索效率低**——想找某个概念或某篇笔记，只能靠文件名关键词搜索，找不到就等于没有
- **知识难以复用**——资料收藏了但很少再翻，沉淀不进自己的认知体系
- **碎片化严重**——同一个话题的内容分散在多个文件和来源，无法聚合查看

### Scope

*What features and boundaries will this tool include, and what will remain out of scope?*

- **文档导入**——支持txt、md、pdf、docx格式，拖入指定文件夹后一条命令完成向量化
- **自然语言问答**——输入问题，系统检索相关段落并由Claude生成回答
- **来源溯源**——每条回答标注来源文档名和相关段落
- **文档管理**——支持单独更新/删除某篇文档，无需重建整个向量库
- **双接入方式**——本地网页界面 + MCP Server供Claude直接调用

Non-goals: 

- 不做用户系统——单人使用，无需登录和权限管理
- 不做云端同步——本地运行，数据不上传
- 不做自动抓取——只处理手动导入的文档，不爬取网页
- 不做文档编辑——知识库只负责存储和检索，文档编辑在导入前由用户自行完成

### Key Flows

*What are the critical user journeys that will drive adoption and daily usage of this tool?*

**Flow 1：导入新文档**

> 将文档放入指定文件夹终端运行一条导入命令系统自动切片、向量化、存入ChromaDB完成，下次问答即可检索到该文档
> 

**Flow 2：自然语言问答（网页）**

> 终端启动本地服务浏览器打开localhost输入问题系统检索相关段落，Claude生成回答，页面显示答案及来源
> 

**Flow 3：通过MCP在Claude中直接调用**

> Claude检测到问题需要查询知识库自动调用MCP工具检索将检索结果融合进回答，标注来源
> 

**Flow 4：更新/删除文档**

> 修改原文件后重新导入，系统覆盖旧版本或运行删除命令，从向量库中移除指定文档
> 

### Requirements

*What are the functional and technical requirements needed to deliver the core user flows?*

**功能要求：**

> 文档导入支持txt、md、pdf、docx格式，自动完成切片和向量化支持单篇文档更新和删除，无需重建整个向量库问答结果必须标注来源文档名和相关段落网页界面支持多轮对话，保留当前会话上下文MCP Server暴露至少两个工具：`search_knowledge_base`（检索）和`list_documents`（查看已导入文档列表）
> 

**技术要求：**

> Embedding模型使用本地BGE-M3，支持中英文混合文档向量数据库使用ChromaDB，数据持久化存储在本地生成模型使用Claude API后端使用FastAPI前端使用简单HTML，无需复杂框架
> 

### Metrics

*What key performance indicators will help us measure whether this tool is delivering value and meeting its goals?*

- 检索准确率——提问后返回的段落与问题相关，主观评估，定期抽查
- 响应时间——单次问答10秒以内
- 导入成功率——新文档导入后可被正常检索到
- 知识库规模——持续追踪已导入文档数量，体现长期维护投入

### TECH STACK

| 组件 | 选型 |
| --- | --- |
| RAG框架 | LlamaIndex |
| 向量数据库 | ChromaDB |
| Embedding | BGE-M3 |
| 生成模型 | Claude API |
| 后端 | FastAPI |
| 前端 | 简单HTML+JS |
| MCP接入 | MCP Python SDK |

### Open Questions

*What critical decisions or clarifications are still needed before we can finalize the design and implementation?*

- 切片策略如何定——按固定字符数切？按段落切？中文文档和英文文档是否需要不同策略？
    - 切片策略：已定，chunk_size=512, overlap=50
- 多轮对话上下文如何处理——网页端是否需要把对话历史也纳入检索？
- 文档分类体系如何设计——是否需要给文档打标签，按类别检索？
    - 文档分类：已定，papers/notes/articles/prds/
- ChromaDB数据是否需要备份机制？

### What We Built

*实际实现与PRD的差异记录*

**保留网页端**
PRD中规划了网页UI + MCP双接入，开发过程中曾考虑只做MCP，最终保留了两种接入方式——网页端适合专注问答场景，MCP适合日常Claude对话中随时调用，两者互补。

**MCP架构调整**
原计划MCP Server直接加载BGE-M3模型，实际发现模型加载时间（约1-2分钟）超过MCP握手超时限制。解决方案：MCP Server改为通过HTTP调用本地FastAPI服务，模型只在api服务启动时加载一次，MCP本身保持轻量。

**文档分类体系**
PRD阶段未定义具体分类，开发完成后根据实际使用需求确定为四类：papers/（论文研究）、notes/（个人笔记）、articles/（收藏文章）、prds/（产品文档），按内容类型而非文件格式分类。

**Embedding模型**
PRD初稿写的是sentence-transformers，经过2026年最新社区对比后调整为BGE-M3，中英文混合检索效果更优，支持8192 token长文档。


---

[Launch Checklist](./Launch_Checklist.csv)