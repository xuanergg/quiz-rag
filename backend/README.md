# Quiz RAG Backend

智能试题问答系统后端服务

## 技术栈

- **FastAPI** - 现代化的Python Web框架
- **LangChain** - LLM应用开发框架
- **Marker** - 学术文档处理库（文字、表格、图片、公式自动识别）
- **MongoDB** - 结构化数据存储
- **Redis** - 缓存
- **Milvus** - 向量数据库
- **MinIO** - 对象存储
- **OpenAI API** - 兼容SiliconFlow平台

## 项目结构

```
app/
├── models/             # MongoDB数据模型
│   ├── knowledge_base.py
│   ├── dataset.py
│   ├── chunk.py
│   └── conversation.py
│
├── schemas/            # Pydantic请求/响应模型
│   ├── auth.py
│   ├── knowledge_base.py
│   ├── dataset.py
│   ├── chunk.py
│   └── qa.py
│
├── routers/            # API路由
│   ├── auth.py        # 认证
│   ├── knowledge_base.py  # 知识库CRUD
│   ├── dataset.py     # 数据集CRUD
│   ├── upload.py      # 文件上传与解析
│   └── qa.py          # 问答接口
│
├── services/           # 业务逻辑层
│   ├── document_parser.py  # Docling文档解析
│   ├── marker_processor.py # Marker文档处理（文字、表格、图片、公式）
│   ├── chunker.py     # 智能分块
│   ├── tagger.py      # 标签生成（两阶段）
│   ├── vector_store.py     # Milvus向量存储
│   ├── rag_engine.py  # RAG核心引擎
│   └── cache_service.py    # Redis缓存
│
├── utils/              # 工具类
│   ├── db_mongo.py    # MongoDB连接
│   ├── db_redis.py    # Redis连接
│   ├── db_milvus.py   # Milvus连接
│   ├── minio_client.py     # MinIO客户端
│   ├── llm_client.py  # LLM客户端
│   ├── jwt_utils.py   # JWT工具
│   └── token_counter.py    # Token计数
│
├── config.py           # 配置管理
├── dependencies.py     # FastAPI依赖注入
└── main.py             # 应用入口
```

## 安装依赖

使用uv进行依赖管理：

```bash
# 安装所有依赖
uv sync

# 添加新依赖
uv add package-name
```

## 配置

复制环境变量示例文件并修改：

```bash
cp .env.example .env
# 编辑.env文件，配置数据库连接和API密钥
```

必要的环境变量：

```bash
# 数据库
MONGO_HOST=115.190.233.159
MONGO_PORT=27017
MONGO_USERNAME=root
MONGO_PASSWORD=xuan1234

# LLM
SILICONFLOW_API_KEY=your-api-key-here
LIGHT_MODEL=siliconflow/Llama-3-8B-Instruct
LARGE_MODEL=siliconflow/DeepSeek-R1-7B-Chat
EMBEDDING_MODEL=siliconflow/bge-large-zh-v1.5

# JWT
JWT_SECRET_KEY=change-this-to-random-secret
```

## 启动服务

### 开发模式

```bash
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 生产模式

```bash
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## API文档

启动服务后访问：

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 核心API

### 认证

```bash
POST /api/auth/login
{
  "username": "admin",
  "password": "admin123"
}
```

### 知识库管理

```bash
# 创建知识库
POST /api/kb/
{
  "name": "数学试卷库",
  "description": "高中数学试卷集合"
}

# 获取知识库列表
GET /api/kb/

# 删除知识库
DELETE /api/kb/{kb_id}
```

### 文件上传

```bash
POST /api/upload/
Content-Type: multipart/form-data
- kb_id: knowledge_base_id
- file: exam_paper.docx
- name: 数学月考试卷
```

### 问答

```bash
# 流式问答
POST /api/qa/stream
{
  "kb_id": "xxx",
  "question": "第一题的解题思路是什么？"
}
```

## 开发

### 运行测试

```bash
uv run pytest
```

### 代码格式化

```bash
uv run black app/
uv run isort app/
```

### 类型检查

```bash
uv run mypy app/
```

## 数据库初始化

首次运行时，系统会自动：
1. 连接MongoDB并创建数据库
2. 连接Redis并测试连接
3. 连接Milvus（按需创建Collection）
4. 连接MinIO并创建Bucket

无需手动初始化。

## 性能优化

### 缓存策略

- Chunk缓存：24小时
- 向量缓存：24小时
- 标签缓存：24小时
- QA缓存：1小时

### 模型选择

- 标签生成：Llama-3-8B（快速）
- 标签校验：DeepSeek-R1（精准）
- 问答：DeepSeek-R1（高质量）
- 向量化：bge-large-zh-v1.5（中文优化）

## 故障排查

### MongoDB连接失败

检查配置和网络：
```bash
mongosh "mongodb://root:xuan1234@115.190.233.159:27017"
```

### Milvus连接失败

检查Milvus服务状态：
```bash
curl http://115.190.233.159:19530/health
```

### MinIO上传失败

检查MinIO访问：
```bash
curl http://115.190.233.159:9000/minio/health/live
```

## 许可证

MIT

