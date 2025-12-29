"""
JWT工具函数
用于生成和验证JWT令牌
"""

from jose import JWTError, jwt
from datetime import datetime, timedelta
from typing import Dict, Optional, Any
from app.config import get_settings


def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """
    生成访问令牌

    Args:
        data: 要编码到令牌中的数据字典
        expires_delta: 令牌过期时间增量，如果为None则使用默认值

    Returns:
        编码后的JWT令牌字符串

    Example:
        >>> token = create_access_token({"user_id": "123", "username": "test"})
    """
    settings = get_settings()

    # 复制数据以避免修改原始字典
    to_encode = data.copy()

    # 设置过期时间
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)

    # 将过期时间添加到payload
    to_encode.update({"exp": expire})

    try:
        # 生成JWT令牌
        encoded_jwt = jwt.encode(
            to_encode,
            settings.JWT_SECRET_KEY,
            algorithm=settings.JWT_ALGORITHM
        )
        return encoded_jwt

    except Exception as e:
        print(f"生成JWT令牌失败: {e}")
        raise


def verify_token(token: str) -> Dict[str, Any]:
    """
    验证并解码JWT令牌

    Args:
        token: JWT令牌字符串

    Returns:
        解码后的payload字典

    Raises:
        JWTError: 当令牌无效或过期时

    Example:
        >>> payload = verify_token("eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...")
        >>> user_id = payload.get("user_id")
    """
    settings = get_settings()

    try:
        # 解码JWT令牌
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM]
        )
        return payload

    except JWTError as e:
        print(f"JWT令牌验证失败: {e}")
        raise
    except Exception as e:
        print(f"JWT令牌处理失败: {e}")
        raise


def decode_token_without_verification(token: str) -> Optional[Dict[str, Any]]:
    """
    解码但不验证JWT令牌（仅用于调试）

    警告：此方法不验证令牌签名，不应在生产环境中使用

    Args:
        token: JWT令牌字符串

    Returns:
        解码后的payload字典，失败则返回None
    """
    try:
        # 解码但不验证
        payload = jwt.decode(
            token,
            options={"verify_signature": False}
        )
        return payload

    except Exception as e:
        print(f"解码JWT令牌失败: {e}")
        return None


def get_token_expire_time(token: str) -> Optional[datetime]:
    """
    获取令牌的过期时间

    Args:
        token: JWT令牌字符串

    Returns:
        过期时间的datetime对象，失败则返回None
    """
    try:
        payload = decode_token_without_verification(token)
        if payload and "exp" in payload:
            # 将时间戳转换为datetime对象
            expire_timestamp = payload["exp"]
            return datetime.fromtimestamp(expire_timestamp)
        return None

    except Exception as e:
        print(f"获取令牌过期时间失败: {e}")
        return None


def is_token_expired(token: str) -> bool:
    """
    检查令牌是否已过期

    Args:
        token: JWT令牌字符串

    Returns:
        如果已过期返回True，否则返回False
    """
    try:
        expire_time = get_token_expire_time(token)
        if expire_time is None:
            return True

        # 比较当前时间和过期时间
        return datetime.utcnow() > expire_time

    except Exception:
        return True


def refresh_token(token: str, expires_delta: Optional[timedelta] = None) -> Optional[str]:
    """
        刷新令牌（如果有效，则生成新令牌）

    Args:
        token: 旧的JWT令牌字符串
        expires_delta: 新令牌的过期时间增量

    Returns:
        新的JWT令牌字符串，失败则返回None
    """
    try:
        # 验证旧令牌
        payload = verify_token(token)

        # 移除过期时间字段（create_access_token会重新添加）
        if "exp" in payload:
            del payload["exp"]

        # 生成新令牌
        new_token = create_access_token(data=payload, expires_delta=expires_delta)
        return new_token

    except Exception as e:
        print(f"刷新令牌失败: {e}")
        return None
