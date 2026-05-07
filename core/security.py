from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext

SECRET_KEY = "backend_secret_key"  # 在生产环境中应使用更安全的密钥
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

MAX_BCRYPT_BYTES = 72

def hash_password(password: str) -> str:
    # 截断密码到最大字节数
    # 注意：这里必须在 encode 前处理，确保截断后的 UTF-8 bytes <= 72
    encoded = password.encode("utf-8")
    if len(encoded) > MAX_BCRYPT_BYTES:
        encoded = encoded[:MAX_BCRYPT_BYTES]
    # 再解码回字符串，passlib 接受 str
    truncated = encoded.decode("utf-8", errors="ignore")
    return pwd_context.hash(truncated)

def verify_password(password: str, hashed_password: str) -> bool:
    # 登录验证也同样截断
    encoded = password.encode("utf-8")
    if len(encoded) > MAX_BCRYPT_BYTES:
        encoded = encoded[:MAX_BCRYPT_BYTES]
    truncated = encoded.decode("utf-8", errors="ignore")
    return pwd_context.verify(truncated, hashed_password)

def create_access_token(data: dict):
    to_encode = data.copy()

    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})

    token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return token


def verify_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None