"""
设置MinIO bucket为公开访问
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from app.utils.minio_client import get_minio_client
from app.config import get_settings
from minio.commonconfig import ENABLED
from minio import Minio

settings = get_settings()

# 连接MinIO
minio_client = get_minio_client()
client = minio_client.get_client()

bucket_name = settings.MINIO_BUCKET

print(f"正在设置 bucket '{bucket_name}' 为公开访问...")

try:
    # 设置bucket policy为公开读取
    policy = f'''{{
        "Version": "2012-10-17",
        "Statement": [
            {{
                "Effect": "Allow",
                "Principal": {{"AWS": ["*"]}},
                "Action": ["s3:GetObject"],
                "Resource": ["arn:aws:s3:::{bucket_name}/*"]
            }}
        ]
    }}'''

    client.set_bucket_policy(bucket_name, policy)
    print(f"✅ 成功设置 bucket '{bucket_name}' 为公开访问")
    print(f"\n现在所有人都可以访问: http://{settings.MINIO_ENDPOINT}/{bucket_name}/ 下的文件")

except Exception as e:
    print(f"❌ 设置失败: {e}")
    print("\n你也可以通过MinIO控制台手动设置:")
    print(f"1. 访问 http://{settings.MINIO_ENDPOINT}")
    print(f"2. 登录后选择 bucket '{bucket_name}'")
    print(f"3. 点击 'Access Policy' -> 设置为 'Public' 或 'Download'")
