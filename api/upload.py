# api/upload.py
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, Query, Body
from starlette.concurrency import run_in_threadpool
from core.minio_service import upload_image, delete_file
from sqlalchemy.orm import Session
from sqlalchemy import or_
from api.auth import get_db
from core.auth_service import get_current_user, get_current_user_optional
from core.minio_service import get_presigned_url
from core.redis_client import redis_client
from fastapi.responses import RedirectResponse
from schemas.auth import CurrentUser
from models.image import Image
from typing import Optional
import uuid

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif"}
router = APIRouter(prefix="/upload", tags=["upload"])

@router.post("/images")
async def upload_image_api(
    file: UploadFile = File(...),
    is_public: bool = Body(False),
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user)
):
    # 👉 1. 校验类型
    if not file.filename:
        raise HTTPException(status_code=400, detail="文件名不能为空")

    ext = file.filename.split(".")[-1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="只允许上传图片")

    # 👉 2. 调用 service 层
    image = await upload_image(db, file, current_user.id, is_public)

    return {
        "id": image.id,
        "filename": image.file_name,
        "url": f"/images/{image.id}"
    }

@router.delete("/images/{filename}")
async def delete_image(
    filename: str,
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user)
):
    # 先查数据库（是否存在）
    image = db.query(Image).filter(Image.object_name == filename).first()
    if not image:
        raise HTTPException(status_code=404, detail="文件不存在")
    
    # 权限检查
    if image.user_id != current_user.id:
        raise HTTPException(403)
    
    # 删除 MinIO（线程池）
    success = await run_in_threadpool(delete_file, filename)
    if not success:
        raise HTTPException(status_code=500, detail="文件删除失败")

    # 删除数据库记录（保持一致性）
    db.delete(image)
    db.commit()

    return {"message": "文件删除成功"}


@router.get("/images/{image_id}")
async def get_image(image_id: int, 
                    db: Session = Depends(get_db), 
                    current_user: Optional[CurrentUser] = Depends(get_current_user_optional), 
                    token: Optional[str] = Query(None)):
    # 查数据库
    image = db.query(Image).filter(Image.id == image_id).first()
    
    if not image:
        raise HTTPException(404, "图片不存在")
    
    # 1. 公开图片 → 直接放行
    if image.is_public:
        pass

    # 2. 临时分享 token
    elif token:
        redis_image_id = redis_client.get(f"share:{token}")
        
        if not redis_image_id or int(redis_image_id) != image.id:
            raise HTTPException(status_code=403, detail="分享链接无效或已过期")

    # 3. 私有图片 → 必须是本人
    else:
        if not current_user or image.user_id != current_user.id:
            raise HTTPException(status_code=403, detail="无权限访问")

    # 获取预签名 URL（线程池）
    url = await run_in_threadpool(get_presigned_url, image.object_name)

    if not url:
        raise HTTPException(500, "获取图片失败")

    # 重定向到 MinIO
    return {"url": url}

@router.post("/images/{image_id}/share")
async def create_share_link(
    image_id: int,
    expire_seconds: int = Body(3600),
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user)
):
    # 1. 查图片
    image = db.query(Image).filter(Image.id == image_id).first()
    
    if not image:
        raise HTTPException(status_code=404, detail="图片不存在")

    # 2. 权限：必须是本人
    if image.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权限操作")

    # 3. 生成 token
    token = str(uuid.uuid4())

    # 4. 写入 Redis（核心🔥）
    redis_client.set(
        f"share:{token}",
        image_id,
        ex=expire_seconds
    )

    # 5. 返回访问链接
    return {
        "share_url": f"/images/{image_id}?token={token}",
        "expire_seconds": expire_seconds
    }

@router.get("/images")
async def list_images(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, le=50),
    db: Session = Depends(get_db),
    current_user: Optional[CurrentUser] = Depends(get_current_user_optional)
):
    offset = (page - 1) * page_size

    query = db.query(Image).filter(
        or_(
            Image.user_id == current_user.id,
            Image.is_public == True
        )
    )

    total = query.count()

    images = query.order_by(Image.created_at.desc()) \
                  .offset(offset) \
                  .limit(page_size) \
                  .all()

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "data": [
            {
                "id": img.id,
                "file_name": img.file_name,
                "is_public": img.is_public,
                "url": f"/images/{img.id}",  # 👈 统一访问入口
            }
            for img in images
        ]
    }