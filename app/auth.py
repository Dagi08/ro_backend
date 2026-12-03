import os
from datetime import datetime, timedelta
from typing import Optional
import bcrypt
import re
from jose import JWTError, jwt
from sqlalchemy.orm import Session
from app.schemas import TokenData
from app.models import UsuarioDB
from dotenv import load_dotenv

load_dotenv()

# ─── Configuración JWT ───────────────────────────────────────────────
SECRET_KEY = os.getenv("JWT_SECRET_KEY")
if not SECRET_KEY:
    raise RuntimeError("Falta JWT_SECRET_KEY en el archivo .env")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 600


def get_password_hash(plain: str) -> str:
    """Genera un hash bcrypt del password dado."""
    return bcrypt.hashpw(plain.encode(), bcrypt.gensalt()).decode()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode(), hashed_password.encode())


def validate_password_owasp(password: str) -> bool:
    """
    OWASP Top 10 Password Policy:
    - Min 8 chars
    - At least 1 uppercase
    - At least 1 lowercase
    - At least 1 number
    - At least 1 special char
    """
    if len(password) < 8:
        return False
    if not re.search(r"[A-Z]", password):
        return False
    if not re.search(r"[a-z]", password):
        return False
    if not re.search(r"[0-9]", password):
        return False
    if not re.search(r"[@_!#$%^&*()<>?/\|}{~:]", password):
        return False
    return True


def get_user(db: Session, username: str) -> Optional[UsuarioDB]:
    return db.query(UsuarioDB).filter(UsuarioDB.correo == username, UsuarioDB.activo == True).first()


def authenticate_user(db: Session, username: str, password: str) -> Optional[UsuarioDB]:
    user = get_user(db, username)
    if not user:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str) -> Optional[TokenData]:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        role: str = payload.get("role")
        if username is None:
            return None
        return TokenData(username=username, role=role)
    except JWTError:
        return None
