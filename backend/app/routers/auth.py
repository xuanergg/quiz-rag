"""
认证路由层
提供用户登录服务和JWT令牌验证
"""

from fastapi import APIRouter, HTTPException, status
from app.schemas.auth import LoginRequest, TokenResponse
from app.utils.jwt_utils import create_access_token

# 创建认证路由
router = APIRouter(
    tags=["认证"]
)

# 临时硬编码管理员账号
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="用户登录",
    description="使用用户名和密码登录，返回JWT访问令牌"
)
async def login(request: LoginRequest) -> TokenResponse:
    """
    用户登录接口

    Args:
        request: 登录请求包含用户名和密码

    Returns:
        TokenResponse: 包含访问令牌的响应

    Raises:
        HTTPException: 如果用户名或密码错误

    Example:
        POST /auth/login
        {
            "username": "admin",
            "password": "admin123"
        }

        Response:
        {
            "access_token": "eyJhbGci...",
            "token_type": "bearer"
        }
    """
    # 验证用户名和密码
    if request.username != ADMIN_USERNAME or request.password != ADMIN_PASSWORD:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 创建JWT令牌
    access_token = create_access_token(
        data={
            "user_id": "admin_001",
            "username": ADMIN_USERNAME
        }
    )

    return TokenResponse(
        access_token=access_token,
        token_type="bearer"
    )
