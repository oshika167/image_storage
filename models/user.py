from sqlalchemy import Column, Integer, String
from db.session import Base
from sqlalchemy import Text

# 定义用户模型（需要继承Base）
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    password = Column(Text, nullable=False)