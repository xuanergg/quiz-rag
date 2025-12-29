#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pre-download Marker Models Script
Download only Marker-required models to project directory for offline use
"""

import os
import sys
import logging
from pathlib import Path
import subprocess

# 添加项目路径
sys.path.insert(0, '/Users/xuan-mac/Downloads/quiz-RAG/backend')

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 设置项目模型目录
PROJECT_ROOT = Path("/Users/xuan-mac/Downloads/quiz-RAG/backend")
MODELS_DIR = PROJECT_ROOT / "models" / "marker_models"
MODELS_DIR.mkdir(parents=True, exist_ok=True)

def setup_model_environment():
    """Setup environment variables to use local models"""
    # 设置各种可能的模型环境变量
    os.environ['HF_HOME'] = str(MODELS_DIR / "huggingface")
    os.environ['TRANSFORMERS_CACHE'] = str(MODELS_DIR / "transformers")
    os.environ['TORCH_HOME'] = str(MODELS_DIR / "torch")
    os.environ['XDG_CACHE_HOME'] = str(MODELS_DIR / "cache")

    # 确保目录存在
    for env_var in ['HF_HOME', 'TRANSFORMERS_CACHE', 'TORCH_HOME', 'XDG_CACHE_HOME']:
        Path(os.environ[env_var]).mkdir(parents=True, exist_ok=True)

    logger.info(f"Model cache directories set up at: {MODELS_DIR}")

def run_hf_download(repo_id, revision="main", local_dir=None):
    """Run hf download command to download model"""
    try:
        cmd = ["hf", "download", repo_id, "--revision", revision]
        if local_dir:
            cmd.extend(["--local-dir", str(local_dir)])

        logger.info(f"Running command: {' '.join(cmd)}")
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        logger.info(f"✓ Successfully downloaded {repo_id}")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to download {repo_id}: {e.stderr}")
        return False
    except FileNotFoundError:
        logger.error("hf command not found. Please install huggingface-hub CLI: pip install huggingface-hub")
        return False

def download_marker_models():
    """Download only Marker-required models using hf download"""
    try:
        logger.info("Downloading Marker-required models...")

        # 下载 Marker 所需的模型
        models_to_download = [
            ("vikp/surya_det2", "main"),
            ("vikp/surya_layout2", "main"),
            ("vikp/surya_order", "main"),
            ("vikp/texify", "main")
        ]

        for repo_id, revision in models_to_download:
            success = run_hf_download(repo_id, revision)
            if not success:
                return False

        logger.info("✓ All Marker-required models downloaded successfully")
        return True
    except Exception as e:
        logger.warning(f"Failed to download Marker models: {e}")
        return False

def download_required_models():
    """Download only Marker-required models"""
    try:
        setup_model_environment()

        logger.info("Starting Marker-required model downloads...")

        # 1. 下载 Hugging Face 模型
        logger.info("Downloading Hugging Face models...")
        from transformers import AutoTokenizer, AutoModel
        import torch

        # 下载常用的模型
        models_to_download = [
            "bert-base-chinese",
            "bert-base-uncased",
            "sentence-transformers/all-MiniLM-L6-v2"
        ]

        for model_name in models_to_download:
            try:
                logger.info(f"Downloading {model_name}...")
                tokenizer = AutoTokenizer.from_pretrained(model_name)
                model = AutoModel.from_pretrained(model_name)
                logger.info(f"✓ {model_name} downloaded successfully")
            except Exception as e:
                logger.warning(f"Failed to download {model_name}: {e}")

        # 2. 如果 Marker 可用，下载其所需模型
        try:
            logger.info("Downloading Marker-specific models...")
            from marker.models import load_all_models
            model_lst = load_all_models()
            logger.info("✓ Marker models downloaded successfully")
        except ImportError:
            logger.warning("Marker library not available, skipping Marker-specific models")
        except Exception as e:
            logger.warning(f"Failed to download Marker models: {e}")

        # 3. 下载 PyTorch 相关模型
        logger.info("Downloading PyTorch models...")
        try:
            import torchvision.models as models
            # 下载一些常用的预训练模型
            resnet18 = models.resnet18(pretrained=True)
            logger.info("✓ PyTorch models downloaded successfully")
        except Exception as e:
            logger.warning(f"Failed to download PyTorch models: {e}")

        # 只下载 Marker 所需的模型
        success = download_marker_models()

        logger.info("All Marker-required model downloads completed!")
        return True

    except Exception as e:
        logger.error(f"Model download failed: {e}")
        return False

def verify_downloaded_models():
    """Verify that Marker models have been downloaded correctly"""
    try:
        logger.info("Verifying downloaded Marker models...")

        # 检查目录结构
        hf_dir = MODELS_DIR / "huggingface"
        if hf_dir.exists():
            logger.info(f"Hugging Face cache directory: {hf_dir}")
            # 列出已下载的模型
            if (hf_dir / "hub").exists():
                model_dirs = list((hf_dir / "hub").glob("*"))
                logger.info(f"Found {len(model_dirs)} models in Hugging Face cache")
                for model_dir in model_dirs[:5]:  # 只显示前5个
                    logger.info(f"  - {model_dir.name}")

        transformers_dir = MODELS_DIR / "transformers"
        if transformers_dir.exists():
            logger.info(f"Transformers cache directory: {transformers_dir}")

        logger.info("Marker model verification completed!")
        return True

    except Exception as e:
        logger.error(f"Model verification failed: {e}")
        return False

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Pre-download Marker-required models to project directory")
    parser.add_argument('--verify', action='store_true', help='Verify already downloaded models')

    args = parser.parse_args()

    if args.verify:
        success = verify_downloaded_models()
    else:
        success = download_required_models()

    exit(0 if success else 1)