from minio import Minio
from core.minio_client import client, external_client
import hashlib
from models.image import Image
from datetime import timedelta
from sqlalchemy.orm import Session
from fastapi.concurrency import run_in_threadpool
import os

BUCKET_NAME = "images"
# 浏览器可访问的 MinIO 地址（经 nginx 代理），用于替换预签名 URL 中的内部 host
MINIO_PUBLIC_HOST = os.getenv("MINIO_EXTERNAL_ENDPOINT")
# 内部 host，用于 URL 替换时匹配
MINIO_INTERNAL_HOST = os.getenv("MINIO_ENDPOINT")

def init_bucket():
    if not client.bucket_exists(BUCKET_NAME):
        client.make_bucket(BUCKET_NAME)


async def upload_file(file_obj, filename, content_type):
    await run_in_threadpool(client.put_object,
        BUCKET_NAME,
        filename,
        file_obj,
        length=-1,  # 不知道大小用 -1
        part_size=10 * 1024 * 1024,
        content_type=content_type
    )
    return f"http://{MINIO_PUBLIC_HOST}/{BUCKET_NAME}/{filename}"


def delete_file(filename: str) -> bool:
    try:
        client.remove_object(BUCKET_NAME, filename)
        return True
    except Exception:
        return False

async def calculate_hash(file):
    # 已经把整个文件加载到内存了
    # 上传前：全读进内存（为了 hash）
    # 上传时：再用流
    content = await file.read()
    await file.seek(0)
    return hashlib.md5(content).hexdigest()


def get_presigned_url(object_name: str) -> str:
    print("Generating presigned URL...")
    try:
        # 用内网 client 生成预签名 URL（必须能连上 MinIO 才能获取 region 计算签名）
        url = client.presigned_get_object(
            BUCKET_NAME,
            object_name,
            expires=timedelta(hours=1)
        )

        # 将 URL 中的内部 host（minio:9000）替换为浏览器可访问的公开地址（localhost:9000）
        # 签名本身不受 host 替换影响，因为 nginx 转发时 proxy_set_header Host $http_host
        # 会把 localhost:9000 原样传给 MinIO，与浏览器请求的 Host 一致，验签通过
        url = url.replace(
            f"http://{MINIO_INTERNAL_HOST}",
            f"http://{MINIO_PUBLIC_HOST}",
            1
        )
        
        print("Generated presigned URL:", url)
        return url

    except Exception as e:
        print("MinIO error:", e)
        return None

async def upload_image(db: Session, file, user_id: int, is_public: bool):

    # 👉 1. 计算 hash
    file_hash = await calculate_hash(file)

    # 👉 2. 查重
    existing = db.query(Image).filter_by(file_hash=file_hash).first()
    if existing:
        return existing

    # 👉 3. 构建 object_name
    object_name = f"{file_hash}_{file.filename}"

    # 👉 4. 上传 MinIO
    await upload_file(file.file, object_name, file.content_type)

    # 👉 5. 计算文件大小
    file.file.seek(0, 2)       # 到文件末尾
    file_size = file.file.tell()  # 获取大小
    file.file.seek(0)          # 复位指针

    # 👉 6. 存数据库
    image = Image(
        user_id=user_id,
        file_name=file.filename,
        object_name=object_name,
        file_size=file_size,
        content_type=file.content_type,
        file_hash=file_hash,
        bucket_name=BUCKET_NAME,

        # 👇 权限字段
        is_public=is_public,
        expires_at=None,
        access_token=None
    )

    db.add(image)
    db.commit()
    db.refresh(image)

    return image