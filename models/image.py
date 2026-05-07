# models/image.py

from sqlalchemy import Column, BigInteger, String, DateTime, Boolean
from datetime import datetime
from db.session import Base


class Image(Base):
    __tablename__ = "images"
    # 唯一标识
    id = Column(BigInteger, primary_key=True, index=True)
    # 用户id
    user_id = Column(BigInteger, nullable=False)
    file_name = Column(String(255), nullable=False)
    object_name = Column(String(255), nullable=False)
    file_size = Column(BigInteger)
    content_type = Column(String(100))
    file_hash = Column(String(64))
    bucket_name = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    # 是否公开（默认私密）
    is_public = Column(Boolean, default=False)
    # 过期时间，临时分享链接（核心功能）
    expires_at = Column(DateTime, nullable=True)
    # 临时访问凭证
    access_token = Column(String(255), nullable=True)