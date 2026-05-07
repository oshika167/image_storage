from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from core.security import verify_token
from core.redis_client import redis_client
from schemas.auth import CurrentUser
from typing import Union

def decode_user_from_token(token: str) -> Union[CurrentUser, None]:
    # 1️⃣ 解析 JWT
    payload = verify_token(token)
    if not payload:
        return None

    user_id = payload.get("sub")
    if not user_id:
        return None

    # 2️⃣ 黑名单检查
    if redis_client.get(f"blacklist:{token}"):
        return None

    # 3️⃣ Redis 单点登录校验
    redis_token = redis_client.get(f"user_token:{user_id}")
    if not redis_token or redis_token != token:
        return None

    # 4️⃣ 返回用户对象
    return CurrentUser(
        id=int(user_id),
        username=payload.get("username")
    )


# 用户认证依赖(强制认证)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")
def get_current_user(token: str = Depends(oauth2_scheme)) -> CurrentUser:

    user = decode_user_from_token(token)

    if not user:
        raise HTTPException(status_code=401, detail="未认证或token无效")

    return user

# 用户认证依赖(非强制认证)
oauth2_scheme_optional = OAuth2PasswordBearer(tokenUrl="/auth/login", auto_error=False)
def get_current_user_optional(token: str = Depends(oauth2_scheme_optional)) -> Union[CurrentUser, None]:

    if not token:
        return None

    # 复用逻辑（推荐抽函数）
    return decode_user_from_token(token)