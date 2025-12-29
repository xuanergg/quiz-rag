#!/bin/bash
set -e

# 1. 创建目录
mkdir -p /data/{mongo,redis,minio,etcd,milvus}
chmod -R 777 /data

# 2. 启动 Redis
docker run -d --name redis --restart=always -p 6379:6379 --memory=512m -v /data/redis:/data redis:6.2-alpine redis-server --appendonly yes --requirepass "xuan1234"

docker run -d --name mongo --restart=always -p 27017:27017 --memory=1g -v /data/mongo:/data/db -e MONGO_INITDB_ROOT_USERNAME=root -e MONGO_INITDB_ROOT_PASSWORD=xuan1234 mongo:7.0 --auth

docker run -d \
--name mongo \
--restart=always \
-p 27017:27017 \
--memory=1g \
-v /data/mongo:/data/db \
-e MONGO_INITDB_ROOT_USERNAME=root \
-e MONGO_INITDB_ROOT_PASSWORD=xuan1234 \
mongo:7.0 --auth --bind_ip_all

# 3. 启动 MinIO
docker run -d --name minio --restart=always -p 9000:9000 -p 9001:9001 --memory=512m -v /data/minio:/data -e "MINIO_ROOT_USER=minioadmin" -e "MINIO_ROOT_PASSWORD=xuan1234" minio/minio:latest server /data --console-address ":9001"

# 4. 等待MinIO并创建Bucket
sleep 10
docker exec minio mc alias set myminio http://127.0.0.1:9000 minioadmin xuan1234
docker exec minio mc mb myminio/a-bucket || true

# 5. 启动ETCD
docker run -d --name etcd --restart=always -p 2379:2379 -p 2380:2380 --memory=256m -v /data/etcd:/etcd-data --env ALLOW_NONE_AUTHENTICATION=yes quay.io/coreos/etcd:v3.5.12 etcd --advertise-client-urls http://0.0.0.0:2379 --listen-client-urls http://0.0.0.0:2379 --data-dir /etcd-data

# 6. 启动Milvus（单行命令，无换行符，避免格式问题）
docker run -d --name milvus --restart=always --link etcd:etcd --link minio:minio -p 19530:19530 -p 9091:9091 --memory=1.5g -v /data/milvus:/var/lib/milvus -e "ETCD_ENDPOINTS=etcd:2379" -e "MINIO_ADDRESS=minio:9000" -e "MINIO_ACCESS_KEY=minioadmin" -e "MINIO_SECRET_ACCESS_KEY=xuan1234" -e "MINIO_BUCKET_NAME=a-bucket" milvusdb/milvus:v2.4.6 milvus run standalone

# 7. 启动Attu（替换为你的服务器IP）
sleep 15
docker run -d --name attu --restart=always -p 8000:3000 -e "MILVUS_URL=172.17.0.1:19530" zilliz/attu:v2.4.6

# 验证
echo "部署完成！当前容器状态："
docker ps



docker stop etcd && docker rm etcd
docker stop milvus && docker rm milvus
docker stop redis && docker rm redis
docker stop mongo && docker rm mongo
docker stop minio && docker rm minio
docker stop attu && docker rm attu






模型来源说明

1. cnocr-v2.3-densenet_lite_136-gru-epoch=004-ft-model.onnx

- 来源: CnOCR (中文 OCR 文字识别库)
- GitHub: https://github.com/breezedeus/CnOCR
- Hugging Face: https://huggingface.co/breezedeus/cnocr-models
- 自动下载位置: ~/.cnocr/2.3/densenet_lite_136-gru/

2. ch_PP-OCRv5_det_infer.onnx

- 来源: CnSTD (文字检测库)
- GitHub: https://github.com/breezedeus/CnSTD
- Hugging Face: https://huggingface.co/breezedeus/cnstd-models
- 自动下载位置: ~/.cnstd/1.2/ppocr/ch_PP-OCRv5_det/

3. pix2text-mfd-1.5.onnx

- 来源: Pix2Text (公式检测模型)
- GitHub: https://github.com/breezedeus/Pix2Text
- Hugging Face: https://huggingface.co/breezedeus/pix2text-mfd-1.5-onnx
- 自动下载位置: ~/.pix2text/1.1/mfd-1.5-onnx/

如何获取模型

方法1: 自动下载(推荐)

安装对应的 Python 包后,首次使用时会自动下载:

# 安装依赖
pip install pix2text>=1.1.0 cnocr cnstd

# 运行测试代码,会自动下载模型到 ~/.pix2text, ~/.cnocr, ~/.cnstd
python -c "from pix2text import Pix2Text; Pix2Text.from_config()"

方法2: 手动从 Hugging Face 下载

访问以下地址直接下载:
- https://huggingface.co/breezedeus/pix2text-mfd-1.5-onnx
- https://huggingface.co/breezedeus/cnstd-ppocr-v5-det
- https://huggingface.co/breezedeus/cnocr-densenet_lite_136-gru

方法3: 从已安装的环境复制

如果你本地已经运行过 Pix2Text,模型会在:
# macOS/Linux
~/.pix2text/1.1/
~/.cnstd/1.2/
~/.cnocr/2.3/

# Windows
C:\Users\<用户名>\.pix2text\1.1\
C:\Users\<用户名>\.cnstd\1.2\
C:\Users\<用户名>\.cnocr\2.3\

你就是从这些位置复制到项目的 backend/pix2text_models/, backend/cnstd_models/, backend/cnocr_models/ 的。

模型在项目中的使用

在 Dockerfile 中(backend/Dockerfile:71-84),这些模型被:
1. 从本地目录复制到容器的 /models/ 目录
2. 创建软链接到默认位置,让库能自动找到它们
3. 避免 Docker 构建时重复下载,加快构建速度

