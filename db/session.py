from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.exc import OperationalError
from core.config import settings

Base = declarative_base()

class DatabaseManager:
    def __init__(self):
        self.engine = None
        self.SessionLocal = None
        self.connected = False
    
    def connect(self):
        if self.connected:
            return True
            
        try:
            db_url = (
                f"mysql+pymysql://{settings.DB_USER}:{settings.DB_PASSWORD}"
                f"@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}?charset=utf8mb4"
            )
            
            # 创建引擎
            self.engine = create_engine(db_url, echo=True)
            self.SessionLocal = sessionmaker(bind=self.engine)
            self.connected = True
            
            # 创建表
            from models import user, image  # 导入模型以确保它们被注册
            Base.metadata.create_all(bind=self.engine)
            return True
            
        except OperationalError as e:
            print(f"fail_bind_database: {e}")
            return False
    
    def get_db(self):
        if not self.connected:
            raise RuntimeError("Database not initialized. Did you forget to call connect()?")
        return self.SessionLocal()
    
    def get_engine(self):
        if not self.connected:
            raise RuntimeError("Database not initialized")      
        return self.engine 

db_manager = DatabaseManager()