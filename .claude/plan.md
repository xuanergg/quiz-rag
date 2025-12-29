# 智能试题问答系统 (Quiz RAG) - 实现计划

## 项目概述

构建一个完整的RAG系统，实现"DOCX试卷上传→结构化解析→精准打标→向量入库→RAG智能问答"全流程。

### 核心目标
- ✅ 标签准确度≥95%
- ✅ 大模型开销降低60%+
- ✅ 流式问答首屏响应≤1s，全量返回≤3s
- ✅ 支持数学/化学试卷的公式、表格、图片精准解析

## 架构设计

### 后端架构 (FastAPI + LangChain)

```
backend/
├── app/
│   ├── main.py                 # FastAPI应用入口
│   ├── config.py               # 配置管理（环境变量）
│   ├── dependencies.py         # 依赖注入
│   │
│   ├── models/                 # 数据模型（MongoDB）
│   │   ├── __init__.py
│   │   ├── user.py            # 用户模型
│   │   ├── knowledge_base.py  # 知识库模型
│   │   ├── dataset.py         # 数据集模型
│   │   ├── chunk.py           # 分块模型
│   │   └── conversation.py    # 对话历史模型
│   │
│   ├── schemas/                # Pydantic请求/响应模型
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── knowledge_base.py
│   │   ├── dataset.py
│   │   ├── chunk.py
│   │   └── qa.py
│   │
│   ├── routers/                # API路由
│   │   ├── __init__.py
│   │   ├── auth.py            # 认证接口
│   │   ├── knowledge_base.py  # 知识库CRUD
│   │   ├── dataset.py         # 数据集CRUD
│   │   ├── chunk.py           # Chunk CRUD
│   │   ├── upload.py          # 文件上传与解析
│   │   └── qa.py              # 问答接口（流式）
│   │
│   ├── services/               # 业务逻辑层
│   │   ├── __init__.py
│   │   ├── document_parser.py # Docling文档解析
│   │   ├── chunker.py         # 分块逻辑（题型识别）
│   │   ├── tagger.py          # 标签生成与校验
│   │   ├── vector_store.py    # Milvus向量存储
│   │   ├── rag_engine.py      # RAG核心引擎
│   │   └── cache_service.py   # Redis缓存服务
│   │
│   └── utils/                  # 工具类
│       ├── __init__.py
│       ├── db_mongo.py        # MongoDB客户端
│       ├── db_redis.py        # Redis客户端
│       ├── db_milvus.py       # Milvus客户端
│       ├── minio_client.py    # MinIO客户端
│       ├── llm_client.py      # SiliconFlow LLM客户端
│       ├── jwt_utils.py       # JWT工具
│       └── token_counter.py   # Token计数工具
│
├── pyproject.toml              # uv依赖配置
├── .env.example                # 环境变量示例
└── README.md                   # 后端文档
```

### 前端架构 (React + Ant Design + Vite)

```
frontend/
├── src/
│   ├── main.tsx               # 应用入口
│   ├── App.tsx                # 主应用组件
│   │
│   ├── pages/                 # 页面组件
│   │   ├── Login.tsx         # 登录页
│   │   ├── KnowledgeBase.tsx # 知识库管理页
│   │   └── QuestionAnswer.tsx # 问答页
│   │
│   ├── components/            # 复用组件
│   │   ├── Layout/
│   │   │   ├── Header.tsx
│   │   │   └── Sidebar.tsx
│   │   ├── KnowledgeBase/
│   │   │   ├── KBList.tsx
│   │   │   ├── KBForm.tsx
│   │   │   └── DatasetUploader.tsx
│   │   ├── QA/
│   │   │   ├── ChatBox.tsx
│   │   │   ├── MessageItem.tsx
│   │   │   └── MarkdownRenderer.tsx  # 支持LaTeX、表格
│   │   └── Common/
│   │       ├── Loading.tsx
│   │       └── ErrorBoundary.tsx
│   │
│   ├── services/              # API服务
│   │   ├── api.ts            # Axios配置
│   │   ├── auth.ts           # 认证API
│   │   ├── knowledgeBase.ts  # 知识库API
│   │   ├── dataset.ts        # 数据集API
│   │   └── qa.ts             # 问答API（SSE流式）
│   │
│   ├── hooks/                 # 自定义Hooks
│   │   ├── useAuth.ts
│   │   ├── useKnowledgeBase.ts
│   │   └── useStreamingQA.ts
│   │
│   ├── utils/                 # 工具函数
│   │   ├── request.ts        # 请求拦截器
│   │   ├── storage.ts        # LocalStorage封装
│   │   └── constants.ts      # 常量定义
│   │
│   ├── styles/                # 样式文件
│   │   └── global.css
│   │
│   └── types/                 # TypeScript类型定义
│       ├── auth.ts
│       ├── knowledgeBase.ts
│       └── qa.ts
│
├── package.json               # pnpm依赖配置
├── vite.config.ts             # Vite配置
├── tsconfig.json              # TypeScript配置
└── README.md                  # 前端文档
```

## 核心技术实现

### 1. 文档解析与分块

**解析流程**：
1. Docling解析DOCX → 提取Markdown（含LaTeX公式）
2. 提取图片 → 上传MinIO → 生成URL → 替换到Markdown中
3. 识别题型（正则匹配题号、选项）
4. 按题型分块：
   - 选择题：题干 + 所有选项为1个Chunk
   - 非选择题：大题分成多个Chunk（每个小问独立），关联父题ID

**分块规则**：
- 单Chunk Token≤500（使用tiktoken计数）
- 包含完整题目信息（题号、题干、选项/小问）
- 保留公式、表格、图片引用

### 2. 标签生成与校验

**两阶段生成**：
```
Stage 1: 轻量模型批量生成
- 模型：siliconflow/Llama-3-8B-Instruct
- 输入：Chunk内容 + 学科信息
- 输出：初步标签（JSON格式）

Stage 2: 大模型校验与优化
- 模型：siliconflow/DeepSeek-R1-7B-Chat
- 输入：Chunk + 初步标签
- 输出：校验后的精准标签
```

**标签结构**：
```json
{
  "knowledge_points": ["化学", "电化学", "电解池"],  // 层级化知识点
  "difficulty": "medium",                          // easy/medium/hard
  "exam_type": "高考",                             // 高考/模拟/联考
  "ability_type": ["理解", "应用"],                // 计算/理解/应用等
  "question_type": "选择题"                        // 题型
}
```

### 3. 向量存储与检索

**Milvus配置**：
- Collection：每个知识库一个Collection
- 向量维度：1024（bge-large-zh-v1.5模型）
- 索引类型：IVF_FLAT
- 相似度度量：COSINE
- Metadata：chunk_id, tags, question_type, difficulty等

**检索优化**：
- 混合检索：向量相似度 + 标签过滤
- Top-K：默认5个相关Chunk
- Score阈值：≥0.7

### 4. Redis缓存策略

**缓存内容**：
```python
# Chunk缓存（按chunk_id）
cache_key = f"chunk:{chunk_id}"
TTL = 86400  # 1天

# 向量缓存（按content hash）
cache_key = f"vector:{content_hash}"
TTL = 86400

# 标签缓存（按chunk_id）
cache_key = f"tags:{chunk_id}"
TTL = 86400

# QA缓存（按question hash）
cache_key = f"qa:{question_hash}"
TTL = 3600  # 1小时
```

### 5. RAG引擎

**LangChain流程**：
```
1. 用户提问 → 向量化（embedding模型）
2. Milvus检索 → 获取Top-K相关Chunks
3. Redis查询缓存（命中则直接返回）
4. 构建Prompt：
   - System: 角色定义
   - Context: 相关Chunks（含公式、图片URL）
   - Question: 用户问题
5. 流式生成答案（DeepSeek-R1模型）
6. 存储对话历史（MongoDB）
7. 缓存结果（Redis）
```

**Prompt模板**：
```python
PROMPT_TEMPLATE = """你是一个专业的教育领域助手，擅长解答中学数学和化学试题。

相关试题内容：
{context}

请基于以上试题内容，回答学生的问题。要求：
1. 准确、清晰、有逻辑
2. 包含解题步骤（如果适用）
3. 引用相关知识点
4. 如果涉及公式，使用LaTeX格式

学生问题：{question}

你的回答：
"""
```

### 6. 流式输出

**后端（FastAPI）**：
```python
from fastapi.responses import StreamingResponse

async def qa_stream(question: str, kb_id: str):
    async def generate():
        async for chunk in rag_engine.stream(question, kb_id):
            yield f"data: {json.dumps({'text': chunk})}\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")
```

**前端（React + SSE）**：
```typescript
const fetchStreamingAnswer = async (question: string, kbId: string) => {
  const response = await fetch('/api/qa/stream', {
    method: 'POST',
    body: JSON.stringify({ question, kb_id: kbId })
  });

  const reader = response.body.getReader();
  const decoder = new TextDecoder();

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    const chunk = decoder.decode(value);
    // 处理SSE数据，更新UI
    updateAnswer(chunk);
  }
};
```

## 实施步骤

### 阶段1：后端基础架构 [5h]
1. ✅ 初始化项目结构（uv项目）
2. ✅ 配置管理（.env + config.py）
3. ✅ 数据库连接（MongoDB、Redis、Milvus、MinIO）
4. ✅ 数据模型定义（User、KnowledgeBase、Dataset、Chunk等）
5. ✅ JWT认证中间件
6. ✅ 基础CRUD接口（知识库、数据集）

### 阶段2：文档解析核心 [8h]
1. ✅ Docling集成（复用现有parse_docs.py逻辑）
2. ✅ 图片提取 + MinIO上传
3. ✅ 题型识别（选择题、非选择题）
4. ✅ 智能分块（Token计数≤500）
5. ✅ 标签生成服务（两阶段）
6. ✅ 向量化服务（embedding模型）
7. ✅ Milvus存储与索引

### 阶段3：RAG问答引擎 [6h]
1. ✅ LangChain集成
2. ✅ 向量检索服务
3. ✅ Prompt工程优化
4. ✅ 流式生成接口
5. ✅ 对话历史存储
6. ✅ Redis缓存集成

### 阶段4：前端开发 [10h]
1. ✅ Vite + React + Ant Design项目初始化
2. ✅ 登录页面（JWT Token存储）
3. ✅ 知识库管理页面
   - 知识库列表、创建、删除
   - 数据集上传组件
   - 解析状态展示（进度条）
4. ✅ 问答页面
   - 知识库选择
   - 聊天界面（流式渲染）
   - Markdown渲染器（支持LaTeX、表格、图片）
5. ✅ API服务封装
6. ✅ 路由配置

### 阶段5：集成测试与优化 [4h]
1. ✅ 端到端测试（上传→解析→问答）
2. ✅ 性能测试（首屏响应时间、缓存命中率）
3. ✅ 标签准确度验证
4. ✅ 错误处理与日志
5. ✅ 文档补充（README、API文档）

## 技术栈详细依赖

### 后端 (pyproject.toml)
```toml
[project]
name = "quiz-rag-backend"
version = "1.0.0"
requires-python = ">=3.12"
dependencies = [
    "fastapi>=0.115.0",
    "uvicorn[standard]>=0.32.0",
    "python-multipart>=0.0.12",

    # LangChain
    "langchain>=0.3.0",
    "langchain-community>=0.3.0",
    "langchain-openai>=0.2.0",

    # Document Processing
    "docling>=2.0.0",
    "docling-core>=2.0.0",

    # Databases
    "pymongo>=4.10.0",
    "redis>=5.2.0",
    "pymilvus>=2.4.0",
    "minio>=7.2.0",

    # LLM & Embeddings
    "openai>=1.54.0",
    "tiktoken>=0.8.0",

    # Authentication
    "python-jose[cryptography]>=3.3.0",
    "passlib[bcrypt]>=1.7.4",

    # Utils
    "pydantic>=2.10.0",
    "pydantic-settings>=2.6.0",
    "python-dotenv>=1.0.0",
]
```

### 前端 (package.json)
```json
{
  "name": "quiz-rag-frontend",
  "version": "1.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "tsc && vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "react": "^18.3.1",
    "react-dom": "^18.3.1",
    "react-router-dom": "^6.28.0",
    "antd": "^5.22.0",
    "axios": "^1.7.0",
    "react-markdown": "^9.0.0",
    "rehype-katex": "^7.0.0",
    "remark-math": "^6.0.0",
    "remark-gfm": "^4.0.0",
    "katex": "^0.16.0"
  },
  "devDependencies": {
    "@types/react": "^18.3.0",
    "@types/react-dom": "^18.3.0",
    "@vitejs/plugin-react": "^4.3.0",
    "typescript": "^5.7.0",
    "vite": "^6.0.0"
  }
}
```

## 关键配置

### 环境变量 (.env)
```bash
# Database Connections
MONGO_HOST=115.190.233.159
MONGO_PORT=27017
MONGO_USERNAME=root
MONGO_PASSWORD=xuan123admin
MONGO_DATABASE=quiz_rag

REDIS_HOST=115.190.233.159
REDIS_PORT=6379
REDIS_PASSWORD=xuan123admin

MINIO_ENDPOINT=http://115.190.233.159:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=xuan123admin
MINIO_BUCKET=quiz-rag

MILVUS_HOST=115.190.233.159
MILVUS_PORT=19530
MILVUS_USERNAME=root
MILVUS_PASSWORD=xuan123admin

# LLM Configuration
SILICONFLOW_API_KEY=sk-kydpmrxtrgjsqfjtlbxehtgqpycwqpagryxvqmetrgdtyofo
SILICONFLOW_BASE_URL=https://cloud.siliconflow.cn/v1

# Model Names
LIGHT_MODEL=siliconflow/Llama-3-8B-Instruct
LARGE_MODEL=siliconflow/DeepSeek-R1-7B-Chat
EMBEDDING_MODEL=siliconflow/bge-large-zh-v1.5

# JWT
JWT_SECRET_KEY=your-secret-key-change-this-in-production
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=1440

# Application
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000
FRONTEND_URL=http://localhost:5173
```

## 性能指标

### 目标
- ✅ 标签准确度：≥95%
- ✅ 首屏响应时间：≤1s
- ✅ 完整回答时间：≤3s
- ✅ 大模型成本降低：≥60%

### 优化策略
1. **缓存优化**：
   - Chunk缓存（Redis）
   - 向量缓存（Redis）
   - QA结果缓存（Redis）

2. **模型分工**：
   - 标签生成：轻量模型（Llama-3-8B）
   - 标签校验：大模型（DeepSeek-R1）
   - 问答：大模型（DeepSeek-R1）
   - 向量化：embedding模型（bge-large-zh）

3. **流式输出**：
   - FastAPI StreamingResponse
   - React SSE实时渲染

4. **向量检索优化**：
   - IVF_FLAT索引
   - Top-K限制（默认5）
   - Score阈值过滤

## 质量保证

### 代码规范
- 清晰的命名（英文，语义化）
- 关键逻辑注释（中文）
- 类型注解（Python、TypeScript）
- 错误处理（try-catch、日志）

### 测试覆盖
- 单元测试（核心服务）
- 集成测试（API端到端）
- 性能测试（响应时间、缓存命中率）

## 交付物

### 后端
- ✅ 完整的FastAPI项目代码
- ✅ pyproject.toml（uv配置）
- ✅ .env.example（环境变量模板）
- ✅ README.md（启动说明、API文档）

### 前端
- ✅ 完整的React项目代码
- ✅ package.json（pnpm配置）
- ✅ README.md（启动说明）

### 启动命令

**后端**：
```bash
cd backend
uv sync
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

**前端**：
```bash
cd frontend
pnpm install
pnpm dev
```

## 风险与挑战

### 技术风险
1. **Docling解析准确性**：需要处理复杂公式、表格
   - 解决方案：测试多个试卷样本，优化解析逻辑

2. **标签准确度**：确保≥95%
   - 解决方案：两阶段校验 + 人工抽检反馈

3. **性能瓶颈**：响应时间≤1s
   - 解决方案：Redis缓存 + 流式输出 + 向量检索优化

### 实施风险
1. **依赖版本兼容**：uv、pnpm、多个数据库
   - 解决方案：锁定版本号，提供完整依赖清单

2. **环境配置**：多个外部服务连接
   - 解决方案：详细的.env配置说明

## 总结

本方案设计了一个完整的、生产级的RAG系统，涵盖：
- ✅ 完整的前后端架构
- ✅ 文档解析、分块、打标、向量化全流程
- ✅ 高性能RAG问答引擎
- ✅ 缓存优化、流式输出
- ✅ 适配uv和pnpm的可运行代码

实施后可直接部署使用，满足所有核心目标和性能指标。
