#!/bin/bash
# Quiz RAG 完整部署流程（使用预构建镜像）

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}   Quiz RAG 完整部署流程${NC}"
echo -e "${GREEN}========================================${NC}\n"

# 1. 构建 Docker 镜像
echo -e "${YELLOW}[1/5] 构建 Docker 镜像...${NC}"
cd /Users/xuan-mac/Downloads/quiz-RAG
docker build -t quiz-rag-backend:latest ./backend
echo -e "${GREEN}✓ 镜像构建完成${NC}\n"

# 2. 导出镜像
echo -e "${YELLOW}[2/5] 导出 Docker 镜像...${NC}"
docker save -o quiz-rag-backend-image.tar quiz-rag-backend:latest
echo -e "${GREEN}✓ 镜像导出完成${NC}\n"

# 3. 压缩镜像
echo -e "${YELLOW}[3/5] 压缩镜像文件...${NC}"
gzip -f quiz-rag-backend-image.tar
IMAGE_SIZE=$(du -h quiz-rag-backend-image.tar.gz | cut -f1)
echo -e "${GREEN}✓ 压缩完成，文件大小: ${IMAGE_SIZE}${NC}\n"

# 4. 上传镜像和部署脚本到服务器
echo -e "${YELLOW}[4/5] 上传文件到服务器...${NC}"
scp quiz-rag-backend-image.tar.gz root@115.190.233.159:/root/
scp deploy-image.sh root@115.190.233.159:/root/
echo -e "${GREEN}✓ 文件上传完成${NC}\n"

# 5. 在服务器上部署
echo -e "${YELLOW}[5/5] 在服务器上执行部署...${NC}"
ssh root@115.190.233.159 "cd /root && chmod +x deploy-image.sh && ./deploy-image.sh"

echo -e "\n${GREEN}========================================${NC}"
echo -e "${GREEN}   部署流程完成！${NC}"
echo -e "${GREEN}========================================${NC}\n"

echo -e "访问地址："
echo -e "  - API 文档: ${GREEN}http://115.190.233.159:8000/docs${NC}"
echo -e "  - 健康检查: ${GREEN}http://115.190.233.159:8000/health${NC}"
echo ""
