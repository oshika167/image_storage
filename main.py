from fastapi import FastAPI
from api import auth
from db.session import db_manager
from contextlib import asynccontextmanager
from core.minio_service import init_bucket
from api.upload import router as upload_router

app = FastAPI()


# 定义生命周期事件，确保在应用启动时连接数据库并创建表
@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🚀 Initializing database...")
    if not db_manager.connect():
        raise RuntimeError("Database init failed")
    yield
    print("🛑 Shutting down...")

app = FastAPI(lifespan=lifespan)

# 初始化 MinIO 存储桶
init_bucket()

# 注册认证路由、把auth.py 里的所有接口“挂到主应用上”
app.include_router(auth.router)

@app.get("/")
def root():
    return {"msg": "running"}

# 注册上传路由
app.include_router(upload_router, prefix="/api")