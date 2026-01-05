from datetime import datetime, timedelta, timezone
from typing import Optional

from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel

from app.core.config import settings

# Şifre hash'leme context'i
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class TokenData(BaseModel):
    """Token payload verisi"""
    user_id: int
    exp: datetime


class Token(BaseModel):
    """Token yanıtı"""
    access_token: str
    token_type: str = "bearer"


def hash_password(password: str) -> str:
    """Şifreyi hash'le"""
    return pwd_context.hash(password)


def get_password_hash(password: str) -> str:
    """Geriye dönük uyumluluk için hash fonksiyonu alias'ı"""
    return hash_password(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Şifreyi hash'iyle karşılaştırarak doğrula"""
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(
    user_id: Optional[int] = None,
    subject: Optional[str] = None,
    expires_delta: Optional[timedelta] = None
) -> str:
    """JWT access token oluştur (subject veya user_id ile uyumlu)"""
    if expires_delta is None:
        expires_delta = timedelta(hours=settings.JWT_EXPIRATION_HOURS)
    
    expire = datetime.now(timezone.utc) + expires_delta
    uid = user_id if user_id is not None else subject
    to_encode = {
        "user_id": uid,
        "exp": expire
    }
    
    encoded_jwt = jwt.encode(
        to_encode,
        settings.JWT_SECRET,
        algorithm=settings.JWT_ALGORITHM
    )
    return encoded_jwt


def verify_token(token: str) -> Optional[int]:
    """JWT token'ı doğrula ve user_id'yi döndür"""
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET,
            algorithms=[settings.JWT_ALGORITHM]
        )
        user_id = payload.get("user_id")
        if user_id is None:
            return None
        try:
            user_id = int(user_id)
        except Exception:
            pass
        return user_id
    except JWTError:
        return None
