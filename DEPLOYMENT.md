# Quiz RAG 后端部署指南

## 📋 部署概述

本指南介绍如何在服务器 **115.190.233.159** 上使用 Docker 部署 Quiz RAG 后端服务。

## 🛠️ 服务架构

部署包含以下服务：

| 服务 | 端口 | 说明 |
|------|------|------|
| **Backend** | 8000 | FastAPI 后端服务 |
| **MongoDB** | 27017 | 主数据库 |
| **Redis** | 6379 | 缓存服务 |
| **Milvus** | 19530 | 向量数据库 |
| **MinIO** | 9000/9001 | 对象存储 |
| **Etcd** | 2379 | Milvus 依赖 |

## 📦 前置要求

### 1. 服务器要求

- **操作系统**: Linux (Ubuntu 20.04+ / CentOS 7+ / Debian 10+)
- **CPU**: 最低 4 核
- **内存**: 最低 8GB
- **磁盘**: 最低 50GB 可用空间
- **网络**: 开放端口 8000, 9000, 9001, 27017, 6379, 19530

### 2. 安装 Docker

```bash
# Ubuntu/Debian
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER

# 安装 Docker Compose
sudo apt update
sudo apt install -y docker-compose-plugin

# 启动 Docker
sudo systemctl start docker
sudo systemctl enable docker

# 验证安装
docker --version
docker compose version
```

### 3. 安装系统工具

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install -y git curl wget

# CentOS/RHEL
sudo yum install -y git curl wget
```

## 🚀 快速部署

### 方式一：一键部署脚本（推荐）

```bash
# 1. 连接到服务器
ssh root@115.190.233.159

# 2. 克隆项目（或上传代码）
git clone <your-repo-url> quiz-RAG
cd quiz-RAG

# 3. 赋予执行权限
chmod +x deploy.sh

# 4. 运行部署脚本
./deploy.sh
```

### 方式二：手动部署

```bash
# 1. 连接到服务器
ssh root@115.190.233.159

# 2. 上传代码到服务器
# 方式 A: 使用 git
git clone <your-repo-url> quiz-RAG
cd quiz-RAG

# 方式 B: 使用 rsync（从本地上传）
rsync -avz --exclude='.git' --exclude='node_modules' \
  /Users/xuan-mac/Downloads/quiz-RAG/ \
  root@115.190.233.159:/root/quiz-RAG/

# 3. 进入项目目录
cd /root/quiz-RAG

# 4. 停止旧容器（如果有）
docker compose down

# 5. 构建并启动所有服务
docker compose up -d --build

# 6. 查看服务状态
docker compose ps

# 7. 查看日志
docker compose logs -f backend
```

## 🔍 验证部署

### 1. 检查容器状态

```bash
docker compose ps
```

所有服务应显示 `Up` 状态。

### 2. 检查健康状态

```bash
# 后端健康检查
curl http://localhost:8000/health

# 预期输出：
# {
#   "status": "healthy",
#   "services": {
#     "mongodb": "healthy",
#     "redis": "healthy",
#     "milvus": "healthy",
#     "minio": "healthy"
#   }
# }
```

### 3. 访问 API 文档

浏览器访问: http://115.190.233.159:8000/docs

### 4. 访问 MinIO 控制台

- 地址: http://115.190.233.159:9001
- 用户名: `minioadmin`
- 密码: `xuan1234`

## 📊 常用管理命令

### 查看日志

```bash
# 查看所有服务日志
docker compose logs -f

# 查看特定服务日志
docker compose logs -f backend
docker compose logs -f mongodb
docker compose logs -f milvus

# 查看最近 100 行日志
docker compose logs --tail=100 backend
```

### 重启服务

```bash
# 重启所有服务
docker compose restart

# 重启特定服务
docker compose restart backend
docker compose restart milvus
```

### 停止服务

```bash
# 停止所有服务（保留数据）
docker compose stop

# 停止并删除容器（保留数据卷）
docker compose down

# 停止并删除所有（包括数据）
docker compose down -v
```

### 更新服务

```bash
# 1. 拉取最新代码
git pull

# 2. 重新构建并启动
docker compose up -d --build

# 3. 查看日志确认
docker compose logs -f backend
```

## 🔧 故障排查

### 后端无法启动

```bash
# 查看后端日志
docker compose logs backend

# 常见问题：
# - 数据库连接失败：检查 MongoDB/Redis/Milvus 是否正常
# - 端口占用：检查 8000 端口是否被占用
# - 依赖安装失败：重新构建镜像
```

### Milvus 连接失败

```bash
# 检查 Milvus 日志
docker compose logs milvus

# 检查 Etcd 状态
docker compose logs etcd

# 重启 Milvus
docker compose restart milvus
```

### MinIO 访问失败

```bash
# 检查 MinIO 日志
docker compose logs minio

# 检查存储桶是否创建
docker compose exec minio mc alias set local http://localhost:9000 minioadmin xuan1234
docker compose exec minio mc ls local
```

### 磁盘空间不足

```bash
# 清理未使用的 Docker 资源
docker system prune -a

# 查看磁盘使用
df -h
docker system df
```

## 🔐 安全建议

### 1. 修改默认密码

编辑 `docker-compose.yml`，修改以下密码：

- MongoDB: `MONGO_INITDB_ROOT_PASSWORD`
- Redis: `--requirepass`
- MinIO: `MINIO_ROOT_PASSWORD`
- JWT: `JWT_SECRET_KEY`

### 2. 配置防火墙

```bash
# Ubuntu/Debian (ufw)
sudo ufw allow 8000/tcp
sudo ufw allow 9000/tcp
sudo ufw allow 9001/tcp
sudo ufw enable

# CentOS/RHEL (firewalld)
sudo firewall-cmd --permanent --add-port=8000/tcp
sudo firewall-cmd --permanent --add-port=9000/tcp
sudo firewall-cmd --permanent --add-port=9001/tcp
sudo firewall-cmd --reload
```

### 3. 使用 HTTPS

建议配置 Nginx 反向代理 + SSL 证书（Let's Encrypt）。

## 📈 性能优化

### 1. 增加资源限制

编辑 `docker-compose.yml`，添加资源限制：

```yaml
services:
  backend:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 4G
        reservations:
          memory: 2G
```

### 2. 配置日志轮转

```yaml
services:
  backend:
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"
```

## 📞 技术支持

如遇到问题，请查看：

1. 后端日志: `docker compose logs backend`
2. 健康检查: `curl http://localhost:8000/health`
3. 容器状态: `docker compose ps`

## 🎯 下一步

部署完成后：

1. ✅ 测试 API: http://115.190.233.159:8000/docs
2. ✅ 配置前端: 更新前端的 API 地址
3. ✅ 上传测试数据: 使用文件上传功能测试
4. ✅ 配置域名（可选）: 使用 Nginx 配置反向代理
