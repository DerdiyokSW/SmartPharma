from typing import Optional, List
from pydantic import BaseModel, EmailStr, field_serializer
from datetime import datetime


# Auth schemas
class UserRegister(BaseModel):
    """Kullanıcı kayıt isteği"""
    email: EmailStr
    password: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "user@example.com",
                "password": "securepassword123"
            }
        }


class UserLogin(BaseModel):
    """Kullanıcı giriş isteği"""
    email: EmailStr
    password: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "user@example.com",
                "password": "securepassword123"
            }
        }


class UserResponse(BaseModel):
    """Kullanıcı yanıt şeması"""
    id: int
    email: str
    is_active: bool
    
    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    """Token yanıt şeması"""
    access_token: str
    token_type: str = "bearer"
    email: Optional[str] = None
    id: Optional[int] = None
    is_active: Optional[bool] = None
    user: UserResponse


class MeResponse(BaseModel):
    """Aktif kullanıcı yanıtı"""
    id: int
    email: str
    is_active: bool
    
    class Config:
        from_attributes = True


# Product schemas
class ProductCreate(BaseModel):
    """Ürün oluşturma şeması"""
    barcode: str
    name: str
    category: Optional[str] = None
    unit_price: Optional[float] = None
    alert_threshold: int = 10
    
    class Config:
        json_schema_extra = {
            "example": {
                "barcode": "7502230212805",
                "name": "Aspirin 500mg",
                "category": "Pain Relief",
                "unit_price": 5.99,
                "alert_threshold": 10
            }
        }


class ProductUpdate(BaseModel):
    """Ürün güncelleme şeması"""
    name: Optional[str] = None
    category: Optional[str] = None
    unit_price: Optional[float] = None
    alert_threshold: Optional[int] = None


class ProductResponse(BaseModel):
    """Ürün yanıt şeması"""
    id: int
    barcode: str
    name: str
    category: Optional[str]
    unit_price: Optional[float]
    alert_threshold: int
    current_stock: Optional[int] = 0  # Güncel stok
    
    class Config:
        from_attributes = True


# Stock schemas
class StockRecordCreate(BaseModel):
    """Stok kaydı oluşturma şeması"""
    product_barcode: str
    quantity: int
    source: str = "camera"
    
    class Config:
        json_schema_extra = {
            "example": {
                "product_barcode": "7502230212805",
                "quantity": 45,
                "source": "camera"
            }
        }


class StockRecordResponse(BaseModel):
    """Stok kaydı yanıtı"""
    id: int
    product_id: int
    quantity: int
    source: str
    
    class Config:
        from_attributes = True


class StockStatusResponse(BaseModel):
    """Güncel stok durumu"""
    barcode: str
    product_name: str
    current_quantity: int
    total_quantity: Optional[int] = None
    alert_threshold: int
    recent_records: List[StockRecordResponse]


# Patient schemas
class PatientResponse(BaseModel):
    """Hasta yanıt şeması"""
    id: int
    tc_no: str
    first_name: str
    last_name: str
    birth_date: datetime
    phone: Optional[str]
    email: Optional[str]
    blood_type: Optional[str]
    chronic_diseases: Optional[List[str]] = None
    allergies: Optional[List[str]] = None
    
    @field_serializer('birth_date')
    def serialize_birth_date(self, dt: datetime, _info):
        return dt.isoformat() if dt else None
    
    class Config:
        from_attributes = True


# Prescription schemas
class PrescriptionResponse(BaseModel):
    """Reçete yanıt şeması"""
    id: int
    patient_id: int
    patient_name: Optional[str] = None  # Hasta adı
    prescription_no: str
    doctor_name: str
    hospital: Optional[str] = None
    diagnosis: Optional[str] = None
    prescription_date: datetime
    is_fulfilled: bool = False
    notes: Optional[str] = None
    item_count: Optional[int] = 0  # İlaç sayısı
    
    @field_serializer('prescription_date')
    def serialize_prescription_date(self, dt: datetime, _info):
        return dt.isoformat() if dt else None
    
    class Config:
        from_attributes = True
