# app/core/startup.py

import time
import redis
from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from db.session import db_manager
from minio import Minio
from core.config import settings


# ✅ MySQL 检查
def check_mysql(max_retries=10, delay=2):
    # 1️⃣ 先 connect，保证 engine 已经创建
    if not db_manager.connect():
        raise RuntimeError("Database init failed")
    for i in range(max_retries):
        try:
            with db_manager.get_engine() as conn:
                conn.execute(text("SELECT 1"))
            print("✅ MySQL ready")
            return
        except OperationalError:
            print(f"⏳ MySQL not ready ({i+1}/{max_retries})...")
            time.sleep(delay)
    raise RuntimeError("❌ MySQL failed")


# ✅ Redis 检查
def check_redis(max_retries=10, delay=2):
    for i in range(max_retries):
        try:
            r = redis.Redis(
                host=settings.REDIS_HOST,
                port=settings.REDIS_PORT,
                password=settings.REDIS_PASSWORD
            )
            r.ping()
            print("✅ Redis ready")
            return r
        except Exception:
            print(f"⏳ Redis not ready ({i+1}/{max_retries})...")
            time.sleep(delay)
    raise RuntimeError("❌ Redis failed")


# ✅ MinIO 检查
def check_minio(max_retries=10, delay=2):
    client = Minio(
        settings.MINIO_HOST,
        access_key=settings.MINIO_ACCESS_KEY,
        secret_key=settings.MINIO_SECRET_KEY,
        secure=False
    )

    for i in range(max_retries):
        try:
            client.list_buckets()
            print("✅ MinIO ready")
            return client
        except Exception:
            print(f"⏳ MinIO not ready ({i+1}/{max_retries})...")
            time.sleep(delay)

    raise RuntimeError("❌ MinIO failed")



# ✅ 统一入口
def init_services():
    print("🚀 Starting service checks...")

    check_mysql()
    check_redis()
    check_minio()

    print("🎉 All services ready!")