#!/bin/bash
# Quiz RAG 一键部署脚本
# 适用于 Linux 服务器（Ubuntu/Debian/CentOS）

set -e  # 遇到错误立即退出

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}   Quiz RAG 后端部署脚本${NC}"
echo -e "${GREEN}========================================${NC}\n"

# 检查 Docker 是否安装
if ! command -v docker &> /dev/null; then
    echo -e "${RED}错误: Docker 未安装${NC}"
    echo "请先安装 Docker:"
    echo "  Ubuntu/Debian: curl -fsSL https://get.docker.com | sh"
    echo "  或访问: https://docs.docker.com/engine/install/"
    exit 1
fi

# 检查 Docker Compose 是否安装
if ! command -v docker compose &> /dev/null; then
    echo -e "${RED}错误: Docker Compose 未安装${NC}"
    echo "请先安装 Docker Compose:"
    echo "  sudo apt install docker-compose-plugin"
    exit 1
fi

echo -e "${GREEN}✓ Docker 环境检查通过${NC}\n"

# 停止并删除旧容器
echo -e "${YELLOW}停止旧容器...${NC}"
docker compose down 2>/dev/null || true

# 构建并启动所有服务
echo -e "${YELLOW}构建并启动服务...${NC}"
docker compose up -d --build

# 等待服务启动
echo -e "${YELLOW}等待服务启动（60秒）...${NC}"
sleep 60

# 检查服务状态
echo -e "\n${GREEN}========================================${NC}"
echo -e "${GREEN}   服务状态检查${NC}"
echo -e "${GREEN}========================================${NC}\n"

docker compose ps

# 检查后端健康状态
echo -e "\n${YELLOW}检查后端 API 健康状态...${NC}"
sleep 5
if curl -f http://localhost:8000/health &> /dev/null; then
    echo -e "${GREEN}✓ 后端 API 运行正常${NC}"
    curl -s http://localhost:8000/health | python3 -m json.tool 2>/dev/null || curl -s http://localhost:8000/health
else
    echo -e "${RED}✗ 后端 API 启动失败，请检查日志:${NC}"
    echo "  docker compose logs backend"
fi

echo -e "\n${GREEN}========================================${NC}"
echo -e "${GREEN}   部署完成！${NC}"
echo -e "${GREEN}========================================${NC}\n"
echo "访问地址:"
echo "  - API 文档: http://115.190.233.159:8000/docs"
echo "  - API 健康检查: http://115.190.233.159:8000/health"
echo "  - MinIO 控制台: http://115.190.233.159:9001 (minioadmin/xuan1234)"
echo ""
echo "常用命令:"
echo "  - 查看日志: docker compose logs -f [service_name]"
echo "  - 重启服务: docker compose restart [service_name]"
echo "  - 停止服务: docker compose down"
echo "  - 查看状态: docker compose ps"
echo ""
