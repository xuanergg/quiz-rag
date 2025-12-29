#!/bin/bash
# Quiz RAG 快速部署脚本（使用预构建镜像）

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}   Quiz RAG 快速部署${NC}"
echo -e "${GREEN}========================================${NC}\n"
#
## 1. 创建数据目录
#echo -e "${YELLOW}创建数据目录...${NC}"
#mkdir -p /data/{mongo,redis,minio,etcd,milvus}
#chmod -R 777 /data
#
## 2. 停止并删除旧容器
#echo -e "${YELLOW}停止旧容器...${NC}"
#docker stop redis mongo minio etcd milvus backend 2>/dev/null || true
#docker rm redis mongo minio etcd milvus backend 2>/dev/null || true
#
## 3. 启动 Redis
#echo -e "${YELLOW}启动 Redis...${NC}"
#docker run -d \
#  --name redis \
#  --restart=always \
#  -p 6379:6379 \
#  --memory=512m \
#  -v /data/redis:/data \
#  redis:6.2-alpine \
#  redis-server --appendonly yes --requirepass "xuan1234"
#
## 4. 启动 MongoDB
#echo -e "${YELLOW}启动 MongoDB...${NC}"
#docker run -d \
#  --name mongo \
#  --restart=always \
#  -p 27017:27017 \
#  --memory=1g \
#  -v /data/mongo:/data/db \
#  -e MONGO_INITDB_ROOT_USERNAME=root \
#  -e MONGO_INITDB_ROOT_PASSWORD=xuan1234 \
#  mongo:7.0 --auth
#
## 5. 启动 MinIO
#echo -e "${YELLOW}启动 MinIO...${NC}"
#docker run -d \
#  --name minio \
#  --restart=always \
#  -p 9000:9000 \
#  -p 9001:9001 \
#  --memory=512m \
#  -v /data/minio:/data \
#  -e "MINIO_ROOT_USER=minioadmin" \
#  -e "MINIO_ROOT_PASSWORD=xuan1234" \
#  minio/minio:latest \
#  server /data --console-address ":9001"
#
## 6. 等待 MinIO 并创建 Bucket
#echo -e "${YELLOW}等待 MinIO 启动并创建存储桶...${NC}"
#sleep 10
#docker exec minio mc alias set myminio http://127.0.0.1:9000 minioadmin xuan1234
#docker exec minio mc mb myminio/quiz-rag || true
#
## 7. 启动 ETCD
#echo -e "${YELLOW}启动 ETCD...${NC}"
#docker run -d \
#  --name etcd \
#  --restart=always \
#  -p 2379:2379 \
#  -p 2380:2380 \
#  --memory=256m \
#  -v /data/etcd:/etcd-data \
#  --env ALLOW_NONE_AUTHENTICATION=yes \
#  quay.io/coreos/etcd:v3.5.12 \
#  etcd --advertise-client-urls http://0.0.0.0:2379 --listen-client-urls http://0.0.0.0:2379 --data-dir /etcd-data
#
## 8. 启动 Milvus
#echo -e "${YELLOW}启动 Milvus...${NC}"
#docker run -d \
#  --name milvus \
#  --restart=always \
#  --link etcd:etcd \
#  --link minio:minio \
#  -p 19530:19530 \
#  -p 9091:9091 \
#  --memory=1.5g \
#  -v /data/milvus:/var/lib/milvus \
#  -e "ETCD_ENDPOINTS=etcd:2379" \
#  -e "MINIO_ADDRESS=minio:9000" \
#  -e "MINIO_ACCESS_KEY=minioadmin" \
#  -e "MINIO_SECRET_ACCESS_KEY=xuan1234" \
#  -e "MINIO_BUCKET_NAME=quiz-rag" \
#  milvusdb/milvus:v2.4.6 \
#  milvus run standalone
#
## 9. 等待所有服务启动
#echo -e "${YELLOW}等待服务启动（15秒）...${NC}"
#sleep 15

# 10. 构建并启动后端
echo -e "${YELLOW}构建后端镜像...${NC}"
cd /root/backend
docker build -t quiz-rag-backend:latest .

echo -e "${YELLOW}启动后端服务...${NC}"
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

# 等待后端启动
echo -e "${YELLOW}等待后端启动（30秒）...${NC}"
sleep 30

# 验证
echo -e "\n${GREEN}========================================${NC}"
echo -e "${GREEN}   部署完成！${NC}"
echo -e "${GREEN}========================================${NC}\n"

echo "容器状态："
docker ps

echo -e "\n检查后端健康状态："
curl -s http://localhost:8000/health | python3 -m json.tool 2>/dev/null || echo "后端启动中..."

echo -e "\n访问地址："
echo "  - API 文档: http://115.190.233.159:8000/docs"
echo "  - MinIO 控制台: http://115.190.233.159:9001"
echo ""
