from core.redis_client import redis_client

def logout_user(user_id: int, token: str):
    key = f"user_token:{user_id}"
    ttl = redis_client.ttl(key)
    if ttl <= 0:  # key 不存在或无过期时间
        ttl = 3600

    # 删除 token
    redis_client.delete(key)

    # 加入黑名单
    redis_client.set(f"blacklist:{token}", 1, ex=ttl)