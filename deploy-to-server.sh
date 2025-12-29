#!/bin/bash
# 快速部署到服务器 115.190.233.159
# 使用方法: ./deploy-to-server.sh

set -e

SERVER="115.190.233.159"
SERVER_USER="root"
SERVER_PATH="/root/quiz-RAG"

echo "========================================"
echo "  上传代码到服务器 $SERVER"
echo "========================================"

# 排除不需要上传的文件
rsync -avz --progress \
  --exclude='.git' \
  --exclude='node_modules' \
  --exclude='__pycache__' \
  --exclude='.venv' \
  --exclude='*.pyc' \
  --exclude='.DS_Store' \
  --exclude='uploads/' \
  --exclude='frontend/' \
  ./ $SERVER_USER@$SERVER:$SERVER_PATH/

echo ""
echo "========================================"
echo "  在服务器上执行部署"
echo "========================================"

ssh $SERVER_USER@$SERVER << 'EOF'
cd /root/quiz-RAG
chmod +x deploy.sh
./deploy.sh
EOF

echo ""
echo "✓ 部署完成！"
echo "访问 http://115.190.233.159:8000/docs 查看 API 文档"
