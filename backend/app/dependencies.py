"""
FastAPI依赖注入
提供JWT认证、用户验证等全局依赖
"""

from typing import Dict, Any
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError
from app.utils.jwt_utils import verify_token
from app.utils.db_mongo import get_db
from pymongo.database import Database


# HTTP Bearer token方案
security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Database = Depends(get_db)
) -> Dict[str, Any]:
    """
    获取当前认证用户的依赖

    从请求头中解析JWT token并验证，返回用户信息

    Args:
        credentials: HTTP Bearer凭证
        db: MongoDB数据库连接

    Returns:
        包含用户信息的字典，包括user_id和username

    Raises:
        HTTPException: 当token无效或用户不存在时

    Example:
        在路由中使用：
        @router.get("/profile")
        async def get_profile(current_user: dict = Depends(get_current_user)):
            return {"user_id": current_user["user_id"]}
    """
    # 获取token
    token = credentials.credentials

    # 定义认证失败异常
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无法验证凭证",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        # 验证并解析token
        payload = verify_token(token)

        # 从payload中提取用户ID
        user_id: str = payload.get("user_id")
        username: str = payload.get("username")

        if user_id is None or username is None:
            raise credentials_exception

    except JWTError:
        raise credentials_exception
    except Exception:
        raise credentials_exception

    # 这里可以添加数据库查询用户是否存在的验证
    # 目前简化处理，直接返回token中的用户信息
    # 例如：可以查询users集合

    # 返回用户信息
    return {
        "user_id": user_id,
        "username": username,
        # 可以从payload中获取其他字段
        **{k: v for k, v in payload.items() if k not in ["user_id", "username", "exp", "iat"]}
    }


async def get_optional_user(
    credentials: HTTPAuthorizationCredentials = Depends(HTTPBearer(auto_error=False)),
    db: Database = Depends(get_db)
) -> Dict[str, Any] | None:
    """
    可选用户认证的依赖

    如果提供了有效的token则返回用户信息，否则返回None
    用于提供某些既允许游客访问也提供用户特定功能的接口

    Args:
        credentials: HTTP Bearer凭证（可选）
        db: MongoDB数据库连接

    Returns:
        包含用户信息的字典或None（未认证）

    Example:
        @router.get("/public-resource")
        async def get_resource(user: dict = Depends(get_optional_user)):
            if user:
                # 已登录用户逻辑
                return {"message": f"Hello {user['username']}"}
            else:
                # 游客用户逻辑
                return {"message": "Hello guest"}
    """
    if credentials is None:
        return None

    try:
        token = credentials.credentials
        payload = verify_token(token)

        user_id: str = payload.get("user_id")
        username: str = payload.get("username")

        if user_id is None or username is None:
            return None

        return {
            "user_id": user_id,
            "username": username,
            **{k: v for k, v in payload.items() if k not in ["user_id", "username", "exp", "iat"]}
        }
    except:
        return None


def verify_admin(current_user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
    """
    验证是否为管理员的依赖

    检查当前用户是否为管理员

    Args:
        current_user: 当前认证的用户信息

    Returns:
        用户信息字典

    Raises:
        HTTPException: 当用户不是管理员时

    Example:
        @router.delete("/admin/delete-user/{user_id}")
        async def delete_user(
            user_id: str,
            admin: dict = Depends(verify_admin)
        ):
            # 只有管理员可以执行
            pass
    """
    # 检查用户是否具有管理员角色
    # 可以基于JWT payload中包含role字段
    is_admin = current_user.get("role") == "admin" or current_user.get("is_admin") is True

    if not is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要管理员权限"
        )

    return current_user
