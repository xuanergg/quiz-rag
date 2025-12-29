# 快速部署命令（复制粘贴执行）

# === 步骤 1: 本地打包代码 ===
cd /Users/xuan-mac/Downloads/quiz-RAG
tar --exclude='.git' --exclude='node_modules' --exclude='__pycache__' \
    --exclude='.venv' --exclude='uploads' --exclude='frontend' \
    -czf quiz-rag-backend.tar.gz \
    backend/ docker-compose.yml deploy.sh DEPLOYMENT.md

echo "✓ 代码已打包为 quiz-rag-backend.tar.gz"

# === 步骤 2: 上传到服务器 ===
scp quiz-rag-backend.tar.gz root@115.190.233.159:/root/

# === 步骤 3: 登录服务器并部署 ===
ssh root@115.190.233.159

# 在服务器上执行：
cd /root
tar -xzf quiz-rag-backend.tar.gz
chmod +x deploy.sh
./deploy.sh

# === 验证部署 ===
# 等待 1 分钟后检查
curl http://localhost:8000/health
# 或访问: http://115.190.233.159:8000/docs
