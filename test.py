from sqlalchemy import create_engine, Column, Integer, String, text
from sqlalchemy.orm import declarative_base, sessionmaker

# 1. 定义数据库连接URL
# 格式：mysql+pymysql://用户名:密码@主机:端口/数据库名?charset=字符集
DATABASE_URL = "mysql+pymysql://your_username:your_password@localhost:3306/your_database?charset=utf8mb4"

# 2. 创建引擎
engine = create_engine(DATABASE_URL, echo=True)  # echo=True 显示SQL日志

# 3. 创建基类和会话工厂
Base = declarative_base()
SessionLocal = sessionmaker(bind=engine)

# 4. 定义数据模型（表结构）
class User(Base):
    __tablename__ = 'users_orm'
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False)

# 5. 创建表（如果不存在）
Base.metadata.create_all(bind=engine)

# 6. 使用会话进行CRUD操作
session = SessionLocal()
try:
    # 插入
    new_user = User(name="ORM用户", email="orm@example.com")
    session.add(new_user)
    # 查询
    users = session.query(User).filter(User.name.like("%用户%")).all()
    for u in users:
        print(f"ORM查询结果: {u.id}, {u.name}, {u.email}")
    session.commit()
except Exception as e:
    session.rollback()
    print(f"错误: {e}")
finally:
    session.close()