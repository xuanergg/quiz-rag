#!/bin/bash
# Quiz RAG 使用预构建镜像部署脚本

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}   Quiz RAG 镜像部署${NC}"
echo -e "${GREEN}========================================${NC}\n"

# 1. 加载 Docker 镜像
IMAGE_FILE="/root/quiz-rag-backend-image.tar.gz"

if [ ! -f "$IMAGE_FILE" ]; then
    echo -e "${RED}错误: 找不到镜像文件 $IMAGE_FILE${NC}"
    exit 1
fi

echo -e "${YELLOW}解压并加载 Docker 镜像...${NC}"
gunzip -c "$IMAGE_FILE" | docker load

echo -e "${GREEN}✓ 镜像加载成功${NC}\n"

# 2. 停止并删除旧的后端容器
echo -e "${YELLOW}停止旧的后端容器...${NC}"
docker stop backend 2>/dev/null || true
docker rm backend 2>/dev/null || true
echo -e "${GREEN}✓ 旧容器已清理${NC}\n"

# 3. 创建 uploads 目录
echo -e "${YELLOW}创建数据目录...${NC}"
mkdir -p /root/backend/uploads
chmod -R 777 /root/backend/uploads
echo -e "${GREEN}✓ 数据目录已创建${NC}\n"

# 4. 启动新的后端容器
echo -e "${YELLOW}启动新的后端服务...${NC}"
docker run -d \
  --name backend \
  --restart=always \
  --link mongo:mongo \
  --link redis:redis \
  --link minio:minio \
  --link milvus:milvus \
  -p 8000:8000 \
  --memory=2g \
  -v /root/backend/uploads:/app/uploads \
  -e MONGO_HOST=mongo \
  -e MONGO_PORT=27017 \
  -e MONGO_USERNAME=root \
  -e MONGO_PASSWORD=xuan1234 \
  -e MONGO_DATABASE=quiz_rag \
  -e REDIS_HOST=redis \
  -e REDIS_PORT=6379 \
  -e REDIS_PASSWORD=xuan1234 \
  -e MINIO_ENDPOINT=http://minio:9000 \
  -e MINIO_ACCESS_KEY=minioadmin \
  -e MINIO_SECRET_KEY=xuan1234 \
  -e MINIO_BUCKET=quiz-rag \
  -e MILVUS_HOST=milvus \
  -e MILVUS_PORT=19530 \
  -e MILVUS_USERNAME=root \
  -e MILVUS_PASSWORD=xuan1234 \
  -e SILICONFLOW_API_KEY=sk-kydpmrxtrgjsqfjtlbxehtgqpycwqpagryxvqmetrgdtyofo \
  -e SILICONFLOW_BASE_URL=https://api.siliconflow.cn/v1 \
  -e LIGHT_MODEL=Qwen/Qwen2-7B-Instruct \
  -e LARGE_MODEL=Qwen/Qwen2.5-7B-Instruct \
  -e EMBEDDING_MODEL=BAAI/bge-large-zh-v1.5 \
  -e RERANK_MODEL=BAAI/bge-reranker-v2-m3 \
  -e JWT_SECRET_KEY=quiz-rag-secret-key-change-this-in-production-2024 \
  -e JWT_ALGORITHM=HS256 \
  -e JWT_ACCESS_TOKEN_EXPIRE_MINUTES=1440 \
  -e BACKEND_HOST=0.0.0.0 \
  -e BACKEND_PORT=8000 \
  -e FRONTEND_URL=http://115.190.233.159:5173 \
  -e CACHE_CHUNK_TTL=86400 \
  -e CACHE_VECTOR_TTL=86400 \
  -e CACHE_TAGS_TTL=86400 \
  -e CACHE_QA_TTL=3600 \
  quiz-rag-backend:latest

echo -e "${GREEN}✓ 后端容器已启动${NC}\n"

# 5. 等待服务启动
echo -e "${YELLOW}等待后端服务启动（30秒）...${NC}"
for i in {1..30}; do
    if curl -s http://localhost:8000/health >/dev/null 2>&1; then
        echo -e "${GREEN}✓ 后端服务已就绪${NC}"
        break
    fi
    echo -n "."
    sleep 1
done
echo ""

# 6. 验证部署
echo -e "\n${GREEN}========================================${NC}"
echo -e "${GREEN}   部署完成！${NC}"
echo -e "${GREEN}========================================${NC}\n"

echo "容器状态："
docker ps --filter name=backend --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

echo -e "\n后端健康检查："
curl -s http://localhost:8000/health | python3 -m json.tool 2>/dev/null || echo "后端启动中，请稍候..."

echo -e "\n查看日志命令："
echo "  docker logs -f backend"

echo -e "\n访问地址："
echo "  - API 文档: http://115.190.233.159:8000/docs"
echo "  - 健康检查: http://115.190.233.159:8000/health"
echo ""
