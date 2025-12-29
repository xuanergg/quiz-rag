# 多阶段构建 - Quiz RAG Backend
# 使用国内镜像源加速构建

# ============================================
# Stage 1: 构建依赖
# ============================================
FROM python:3.12-slim AS builder

# 设置工作目录
WORKDIR /build

# 配置 apt 国内镜像源 (阿里云) 并安装构建依赖
RUN sed -i 's/deb.debian.org/mirrors.aliyun.com/g' /etc/apt/sources.list.d/debian.sources && \
    sed -i 's/security.debian.org/mirrors.aliyun.com/g' /etc/apt/sources.list.d/debian.sources && \
    apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    gfortran \
    libgomp1 \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libglx0 \
    libgthread-2.0-0 \
    libcairo2 \
    libpango-1.0-0 \
    libatk1.0-0 \
    libgtk-3-0 \
    poppler-utils \
    && rm -rf /var/lib/apt/lists/*

# 安装 uv (Python 包管理器，比 pip 快 10-100 倍)
# 使用清华镜像下载 uv
ENV UV_INSTALL_DIR=/usr/local
RUN pip install --no-cache-dir -i https://pypi.tuna.tsinghua.edu.cn/simple uv

# 复制依赖文件先进行缓存
COPY pyproject.toml uv.lock ./

# 使用 uv 安装依赖 (使用清华镜像)
ENV UV_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple
RUN uv sync --frozen --no-dev --no-editable

# 复制应用代码
COPY app ./app
COPY scripts ./scripts

# ============================================
# Stage 2: 运行时镜像
# ============================================
FROM python:3.12-slim

# 设置时区
ENV TZ=Asia/Shanghai
ENV DEBIAN_FRONTEND=noninteractive

# 配置 apt 国内镜像源 (阿里云) 并安装运行时依赖
RUN sed -i 's/deb.debian.org/mirrors.aliyun.com/g' /etc/apt/sources.list.d/debian.sources && \
    sed -i 's/security.debian.org/mirrors.aliyun.com/g' /etc/apt/sources.list.d/debian.sources && \
    apt-get update && apt-get install -y --no-install-recommends \
    libgomp1 \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender1 \
    libglx0 \
    libgthread-2.0-0 \
    libcairo2 \
    libpango-1.0-0 \
    libatk1.0-0 \
    libgtk-3-0 \
    poppler-utils \
    curl \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# 设置工作目录
WORKDIR /app

# 设置 Python 环境变量
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    # 配置 HuggingFace 镜像 (模型下载)
    HF_ENDPOINT=https://hf-mirror.com \
    # 配置 UV 镜像
    UV_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple

# 从构建阶段复制虚拟环境和代码
COPY --from=builder /build/.venv /app/.venv
COPY --from=builder /build/app /app/app
COPY --from=builder /build/scripts /app/scripts
COPY --from=builder /build/pyproject.toml /app/

# 创建必要的目录
RUN mkdir -p /app/uploads /app/models_cache /app/logs && \
    chmod -R 755 /app/uploads /app/models_cache /app/logs

# 将虚拟环境 bin 目录加入 PATH
ENV PATH="/app/.venv/bin:$PATH"


# 暴露端口
EXPOSE 8000

# 启动命令 (使用 uvicorn)
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]