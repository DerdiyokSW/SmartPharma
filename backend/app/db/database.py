from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

from app.core.config import settings

# Engine oluştur - Optimize edilmiş pool ayarları
engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_pre_ping=True,  # Kullanmadan önce bağlantıyı doğrula
    pool_size=20,        # Maksimum 20 aktif bağlantı
    max_overflow=10,     # 10 ek bağlantı izin ver
    pool_recycle=3600,   # Her saat bağlantıları yenile
    pool_timeout=30,     # 30 saniye bağlantı bekleme
    connect_args={
        "options": "-c timezone=utc",
        "connect_timeout": 10
    } if "postgresql" in settings.DATABASE_URL else {}
)

# Session factory oluştur
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    expire_on_commit=False
)

# Modeller için base class oluştur
Base = declarative_base()


def get_db() -> Session:
    """Veritabanı session'u almak için dependency"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
