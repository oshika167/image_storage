import redis
import os
from dotenv import load_dotenv

load_dotenv(dotenv_path="config/.env")
# 从环境变量加载 Redis 配置
redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST", "localhost"),
    port=int(os.getenv("REDIS_PORT")),
    db=int(os.getenv("REDIS_DB")),
    password=os.getenv("REDIS_PASSWORD"),
    decode_responses=True  # 返回 str 而不是 bytes
)