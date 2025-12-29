"""
MinIO对象存储客户端封装
"""

from minio import Minio
from minio.error import S3Error
from io import BytesIO
from typing import Optional
from functools import lru_cache
from app.config import get_settings


class MinIOClient:
    """MinIO客户端封装类"""

    _instance = None
    _client: Minio = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def connect(self):
        """连接到MinIO"""
        if self._client is None:
            settings = get_settings()
            # 清理endpoint中的http://前缀
            endpoint = settings.MINIO_ENDPOINT.replace("http://", "").replace("https://", "")
            self._client = Minio(
                endpoint=endpoint,
                access_key=settings.MINIO_ACCESS_KEY,
                secret_key=settings.MINIO_SECRET_KEY,
                secure=False  # 使用HTTP
            )

            # 确保bucket存在，如果不存在则创建
            self._ensure_bucket(settings.MINIO_BUCKET)
            print(f"已连接到MinIO数据库: {settings.MINIO_ENDPOINT}")

    def _ensure_bucket(self, bucket_name: str):
        """确保bucket存在"""
        if not self._client.bucket_exists(bucket_name):
            self._client.make_bucket(bucket_name)
            print(f"已创建Bucket '{bucket_name}'")

    def get_client(self) -> Minio:
        """获取MinIO客户端"""
        if self._client is None:
            self.connect()
        return self._client

    def upload_file(self, file_data: bytes, object_name: str, content_type: str = "application/octet-stream") -> str:
        """上传文件"""
        settings = get_settings()
        client = self.get_client()

        try:
            # 将字节数据上传到MinIO
            client.put_object(
                bucket_name=settings.MINIO_BUCKET,
                object_name=object_name,
                data=BytesIO(file_data),
                length=len(file_data),
                content_type=content_type
            )

            # 返回文件URL
            url = f"{settings.MINIO_ENDPOINT}/{settings.MINIO_BUCKET}/{object_name}"
            return url

        except S3Error as e:
            print(f"从MinIO上传文件失败: {e}")
            raise

    def download_file(self, object_name: str) -> Optional[bytes]:
        """下载文件"""
        settings = get_settings()
        client = self.get_client()

        try:
            response = client.get_object(
                bucket_name=settings.MINIO_BUCKET,
                object_name=object_name
            )
            data = response.read()
            response.close()
            response.release_conn()
            return data

        except S3Error as e:
            print(f"从MinIO下载文件失败: {e}")
            return None

    def delete_file(self, object_name: str):
        """删除文件"""
        settings = get_settings()
        client = self.get_client()

        try:
            client.remove_object(
                bucket_name=settings.MINIO_BUCKET,
                object_name=object_name
            )
            print(f"已删除文件: {object_name}")

        except S3Error as e:
            print(f"从MinIO删除文件失败: {e}")

    def list_files(self, prefix: str = "") -> list:
        """列出文件"""
        settings = get_settings()
        client = self.get_client()

        try:
            objects = client.list_objects(
                bucket_name=settings.MINIO_BUCKET,
                prefix=prefix,
                recursive=True
            )
            return [obj.object_name for obj in objects]

        except S3Error as e:
            print(f"从MinIO列出文件列表失败: {e}")
            return []

    def get_presigned_url(self, object_name: str, expires_hours: int = 24) -> str:
        """获取预签名URL"""
        from datetime import timedelta
        settings = get_settings()
        client = self.get_client()

        try:
            # 生成预签名URL
            presigned_url = client.presigned_get_object(
                bucket_name=settings.MINIO_BUCKET,
                object_name=object_name,
                expires=timedelta(hours=expires_hours)
            )
            return presigned_url

        except S3Error as e:
            print(f"生成预签名URL失败: {e}")
            # 如果生成预签名URL失败，返回直接访问URL
            return f"{settings.MINIO_ENDPOINT}/{settings.MINIO_BUCKET}/{object_name}"

    def delete_files_by_prefix(self, prefix: str) -> int:
        """按前缀批量删除文件

        Args:
            prefix: 对象名前缀，如 "temp_ocr/" 或 "quiz_xxx/"

        Returns:
            删除的文件数量
        """
        settings = get_settings()
        client = self.get_client()

        try:
            objects = client.list_objects(
                bucket_name=settings.MINIO_BUCKET,
                prefix=prefix,
                recursive=True
            )

            delete_count = 0
            for obj in objects:
                client.remove_object(
                    bucket_name=settings.MINIO_BUCKET,
                    object_name=obj.object_name
                )
                delete_count += 1
                print(f"  已删除: {obj.object_name}")

            return delete_count

        except S3Error as e:
            print(f"批量删除失败: {e}")
            return 0

    def list_storage_info(self, prefix: str = "") -> dict:
        """列出存储信息（按前缀统计）

        Args:
            prefix: 对象名前缀

        Returns:
            统计信息字典
        """
        settings = get_settings()
        client = self.get_client()

        try:
            objects = client.list_objects(
                bucket_name=settings.MINIO_BUCKET,
                prefix=prefix,
                recursive=True
            )

            total_count = 0
            total_size = 0
            prefix_stats = {}

            for obj in objects:
                total_count += 1
                total_size += obj.size

                # 按一级前缀统计
                first_part = obj.object_name.split('/')[0] if '/' in obj.object_name else obj.object_name
                if first_part not in prefix_stats:
                    prefix_stats[first_part] = {'count': 0, 'size': 0}
                prefix_stats[first_part]['count'] += 1
                prefix_stats[first_part]['size'] += obj.size

            return {
                'total_count': total_count,
                'total_size': total_size,
                'total_size_mb': round(total_size / 1024 / 1024, 2),
                'prefix_stats': prefix_stats
            }

        except S3Error as e:
            print(f"获取存储信息失败: {e}")
            return {'total_count': 0, 'total_size': 0, 'prefix_stats': {}}


@lru_cache()
def get_minio_client() -> MinIOClient:
    """获取MinIO客户端封装实例"""
    return MinIOClient()