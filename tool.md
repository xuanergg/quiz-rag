
链接信息:
服务	端口	用户名	密码	连接链接 / 方式
Redis	6379	无	xuan123admin	命令行：redis-cli -h 115.190.233.159 -p 6379 -a xuan123admin
MongoDB	27017	root	xuan123admin	命令行：mongo "mongodb://root:xuan123admin@115.190.233.159:27017/admin"
MinIO	9000（API）	admin	xuan123admin	API 链接：http://115.190.233.159:9000
SDK 配置：endpoint=http://115.190.233.159:9000
MinIO	9001（控制台）	admin	xuan123admin	浏览器链接：http://115.190.233.159:9001
Milvus	19530	root	xuan123admin	SDK 链接：http://115.190.233.159:19530（pymilvus/Java SDK 使用）
Attu	8000（可视化）	root	xuan123admin	浏览器链接：http://115.190.233.159:8000



ssh root@115.190.233.159


curl https://cloud.siliconflow.cn/v1/chat/completions \
-H "Content-Type: application/json" \
-H "Authorization: Bearer sk-kydpmrxtrgjsqfjtlbxehtgqpycwqpagryxvqmetrgdtyofo" \
-d '{
"model": "Qwen/Qwen-7B-Chat",
"messages": [{"role": "user", "content": "Hello"}]
}'


• 入库流程

- 入口：先通过 POST /api/v1/knowledge-base 创建知识库（backend/app/routers/knowledge_base.py），上传接口要求 kb_id 存在。
- 提交上传：POST /api/v1/upload/（JWT校验，backend/app/routers/upload.py）接收 kb_id、subject、file，校验扩展名（docx/pdf/txt），文件落盘到 backend/uploads，Mongo
  datasets 写入一条记录（upload_status=uploading、parsed_status=pending 等），然后把 process_document 加入后台任务并返回 dataset_id。
- 解析阶段：process_document 将 parsed_status 置为 parsing，DocumentParserService.parse_document（backend/app/services/document_parser.py）用 Docling 把 DOCX 转
  Markdown，统计公式数，python-docx 抽取图片上传到 MinIO（app/utils/minio_client.py），再把占位符替换为 MinIO URL。
- 分块阶段：ChunkerService.chunk_document（backend/app/services/chunker.py）按题号/子题号正则切题，类型识别（选择/非选择/未知），token 超长会按 500 token 限制切分或
  截断，生成带题号、题型、元数据的 chunk。
- 打标签：TaggerService.generate_tags（backend/app/services/tagger.py）两阶段LLM调用（轻模型生成、重模型校验），产出 knowledge_points/difficulty/exam_type/
  ability_type/question_type 标签附着到每个 chunk。
- 入库与向量化：为每个 chunk 生成统一 ID kb_{kb_id}_dataset_{dataset_id}_chunk_{idx}；Mongo chunks 插入文本+标签+元数据；VectorStoreService.store_vectors（backend/
  app/services/vector_store.py）先经 Redis 缓存查 embedding，再用 llm_client.get_embedding 生成向量，Milvus collection kb_{kb_id} 写入 id/chunk_id/vector/content/
  metadata。
- 收尾：成功时 datasets 更新 upload_status=completed、parsed_status=completed、chunk_count；异常时写 upload_status/parsed_status=failed 与 error_message。状态查询用
  GET /api/v1/upload/status/{dataset_id}。



#发布命令
cd /Users/xuan-mac/Downloads/quiz-RAG
tar --exclude='.git' --exclude='node_modules' --exclude='__pycache__' --exclude='.venv' --exclude='backend/uploads' --exclude='frontend' -czf quiz-rag-fast.tar.gz backend/ docker-compose.yml deploy-fast.sh


#./upload-fast.exp
scp quiz-rag-fast.tar.gz root@115.190.233.159:/root/
#./deploy-fast-exec.exp
cd /root && tar -xzf quiz-rag-fast.tar.gz

cd /root/backend
nohup docker build --no-cache -t quiz-rag-backend:latest . > build.log 2>&1 &
tail -f build.log



colima start
colima stop



cd /Users/xuan-mac/Downloads/quiz-RAG

# 构建镜像
docker build -t quiz-rag-backend:latest ./backend

# 导出镜像
docker save -o quiz-rag-backend-image.tar quiz-rag-backend:latest


# 上传镜像和部署脚
scp quiz-rag-backend-image.tar root@115.190.233.159:/root/

docker load -i quiz-rag-backend-image.tar

docker run -d \
--name quiz-rag-backend-new \
-p 8000:8000 \
--env-file /root/.env \
--restart unless-stopped \
quiz-rag-backend:latest \
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 1


uv sync --index-url https://pypi.tuna.tsinghua.edu.cn/simple/


mkdir -p /root/backend/uploads
chmod 755 /root/backend/uploads

cd /root/backend

docker run -d \
--name quiz-rag-backend \
-p 8000:8000 \
--env-file .env \
-v /root/backend/uploads:/app/uploads \
--memory=2g \
quiz-rag-backend:latest

ssh  root@115.190.233.159

[pyproject.toml](pyproject.toml)


[测试测试公式.docx](doc/%E6%B5%8B%E8%AF%95%E6%B5%8B%E8%AF%95%E5%85%AC%E5%BC%8F.docx)

Docling 启动时需要从 Hugging Face Hub 下载 docling-layout-heron 模型
export HF_ENDPOINT=https://hf-mirror.com

pip3 install -i https://mirrors.aliyun.com/pypi/simple 'pix2tex[all]'

官方地址（GitHub）：https://github.com/lukas-blecher/LaTeX-OCR/releases/download/v0.0.1/weights.pth
国内镜像（备用）：https://hf-mirror.com/lukas-blecher/LaTeX-OCR/resolve/main/weights.pth


conda deactivate
conda activate backend

docker run -d --name quiz-rag-backend -p 8000:8000 quiz-rag-backend:latest
docker logs -f quiz-rag-backend

docker container prune -f
docker image prune -f
docker system prune -f

docker pull swr.cn-north-4.myhuaweicloud.com/ddn-k8s/docker.io/library/python:3.12-slim
docker tag  swr.cn-north-4.myhuaweicloud.com/ddn-k8s/docker.io/library/python:3.12-slim  docker.io/library/python:3.12-slim



[densenet_lite_136-gru](backend/cnocr_models/2.3/densenet_lite_136-gru)
[ch_PP-OCRv5_det](backend/cnstd_models/1.2/ppocr/ch_PP-OCRv5_det)
[1.1](backend/pix2text_models/1.1)

cnocr-v2.3-densenet_lite_136-gru-epoch%3D004-ft-model.onnx
ch_PP-OCRv5_det_infer.onnx
pix2text-mfd-1.5.onnx


PyMuPDF 
PaddleOCR 
LayoutParser 





布局检测

模型路径：models/Layout/YOLO/doclayout_yolo_docstructbench_imgsz1280_2501.pt

类型：YOLOv10 布局检测

作用：检测 PDF 中的文本块、公式块、表格块、图片块等，并输出边界框和类别。

2️⃣ 公式块检测

模型路径：models/MFD/YOLO/yolo_v8_ft.pt

类型：YOLOv8 多公式检测（Multi-Formula Detection, MFD）

作用：精确定位 PDF 中的公式区域。

3️⃣ 公式识别 / 文本生成

模型路径：models/MFR/unimernet_hf_small_2503（包含 model.safetensors）

类型：UniMerNet Transformer 模型

作用：将公式块图片或文本块内容生成 LaTeX 或可编辑文本。

4️⃣ OCR

模型路径：models/OCR/paddleocr_torch*

类型：PaddleOCR Torch 版（支持多语言）

作用：识别文本块的文字内容。

5️⃣ 阅读顺序

模型路径：models/ReadingOrder/layout_reader/model.safetensors

类型：Layout Reader

作用：判断各块的阅读顺序，保证 Markdown 输出顺序与原 PDF 一致。

6️⃣ 表格识别

模型路径：models/TabRec/SlanetPlus/slanet-plus.onnx

类型：SlanetPlus ONNX 表格识别

作用：将 PDF 表格块解析成结构化表格，可导出 Markdown 或 Excel。

7️⃣ 视觉语言模型（VLM）

模型路径：OpenDataLab/MinerU2.0-2505-0.9B (model.safetensors)

类型：大型视觉语言 Transformer 模型

作用：跨模态理解，增强复杂布局、图文关系和公式解析能力。


layout-parser

du -sh /var/lib/docker/containers/*/*-json.log | sort -h
truncate -s 0 /var/lib/docker/containers/ed3c5ae235ae653b81a1b1ae28d85026bbc16dd90a9b151dbb48f80f0d4ef9e0/*-json.log


