from fastapi import APIRouter, Depends, HTTPException, Header, Request
from sqlalchemy.orm import Session
from db.session import db_manager
from models.user import User
from schemas.auth import UserCreate, UserLogin, CurrentUser
from core.security import hash_password, verify_password, create_access_token
from core.security import verify_token
from fastapi.security import OAuth2PasswordBearer
from fastapi.security import OAuth2PasswordRequestForm
from core.redis_client import redis_client
from core.redis_service import logout_user
from core.auth_service import get_current_user, oauth2_scheme


ACCESS_TOKEN_EXPIRE_MINUTES = 60
router = APIRouter(prefix="/auth", tags=["auth"])


# 依赖注入 DB
def get_db():
    db = db_manager.get_db()
    try:
        yield db
    finally:
        db.close()

@router.post("/register")
def register(user: UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.username == user.username).first()
    if db_user:
        raise HTTPException(400, "User already exists")

    new_user = User(
        username=user.username,
        password=hash_password(user.password)
    )
    db.add(new_user)
    db.commit()
    return {"msg": "register success"}


@router.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    db_user = db.query(User).filter(User.username == form_data.username).first()

    if not db_user:
        raise HTTPException(400, "User not found")

    if not verify_password(form_data.password, db_user.password):
        raise HTTPException(400, "Wrong password")
    
    
    token = create_access_token({"sub": str(db_user.id)})

   # ✅ 2. 写入 Redis（核心！！）
    redis_client.set(
        f"user_token:{db_user.id}",
        token,
        ex=ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )
    
    return {
        "access_token": token,
        "token_type": "bearer"
    }

@router.post("/logout")
def logout(
    current_user: CurrentUser = Depends(get_current_user),
    token: str = Depends(oauth2_scheme)
):
    logout_user(current_user.id, token)
    return {"msg": "已下线"}


# 测试登录状态的接口
@router.get("/me")
def get_me(current_user=Depends(get_current_user)):
    return current_user