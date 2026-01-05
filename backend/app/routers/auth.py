from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import User
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    verify_token,
)
from app.routers.schemas import UserRegister, UserLogin, TokenResponse, MeResponse

router = APIRouter(tags=["auth"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_200_OK)
async def register(user_data: UserRegister, db: Session = Depends(get_db)):
    """Üyeni kullanıcı kaydı oluştur"""
    # Email zaten var mı kontrol et
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Bu email adresi zaten kayıtlı"
        )
    
    # Kullanıcıyı oluştur
    hashed_pwd = hash_password(user_data.password)
    user = User(email=user_data.email, hashed_password=hashed_pwd)
    db.add(user)
    db.commit()
    db.refresh(user)
    
    # Token oluştur
    access_token = create_access_token(user.id)
    
    # Token + kullanıcı bilgilerini düz ve iç içe dön
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "email": user.email,
        "id": user.id,
        "is_active": user.is_active,
        "user": {
            "id": user.id,
            "email": user.email,
            "is_active": user.is_active
        }
    }


@router.post("/login", response_model=TokenResponse)
async def login(user_data: UserLogin, db: Session = Depends(get_db)):
    """Kullanıcı giriş yapar ve token alır"""
    # Kullanıcıyı bul
    user = db.query(User).filter(User.email == user_data.email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Geçersiz kimlik bilgileri"
        )
    
    # Şifreyi doğrula
    if not verify_password(user_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Geçersiz kimlik bilgileri"
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Kullanıcı hesabı aktif değil"
        )
    
    # Token oluştur
    access_token = create_access_token(user.id)
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "email": user.email,
        "id": user.id,
        "is_active": user.is_active,
        "user": {
            "id": user.id,
            "email": user.email,
            "is_active": user.is_active
        }
    }


async def get_current_user(
    authorization: str = Header(None),
    db: Session = Depends(get_db)
) -> User:
    """Header'daki token ile mevcut kullanıcıyı dönen dependency"""
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Kimlik doğrulaması yapılmadı"
        )
    
    # Bearer şemasından token'ı çıkar
    token = authorization
    if token.startswith("Bearer "):
        token = token[7:]
    
    user_id = verify_token(token)
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Geçersiz veya süresi dolmuş token"
        )
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Kullanıcı bulunamadı"
        )
    
    return user


@router.get("/me", response_model=MeResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    """Giriş yapmış kullanıcının bilgilerini getir"""
    return {
        "id": current_user.id,
        "email": current_user.email,
        "is_active": current_user.is_active
    }
