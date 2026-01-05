# -*- coding: utf-8 -*-
"""Veritabanı modelleri"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean, Text, JSON
from sqlalchemy.orm import relationship

from app.db.database import Base


class User(Base):
    """Kullanıcı modeli (kimlik doğrulama)"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Product(Base):
    """Ürün modeli - eczane ürünü/ilaç"""
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    barcode = Column(String(255), unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=False)
    category = Column(String(100), nullable=True)
    unit_price = Column(Float, nullable=True)
    alert_threshold = Column(Integer, default=10, nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # İlişkiler
    stock_records = relationship("StockRecord", back_populates="product", cascade="all, delete-orphan")
    trends = relationship("TrendAnalysis", back_populates="product", cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="product", cascade="all, delete-orphan")
    recommendations = relationship("Recommendation", back_populates="product", cascade="all, delete-orphan")


class StockRecord(Base):
    """Stok kaydı modeli - envanter değişikliklerini tutar"""
    __tablename__ = "stock_records"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    quantity = Column(Integer, nullable=False)
    source = Column(String(100), nullable=False)  # örn: "camera", "manual", "delivery"
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # İlişkiler
    product = relationship("Product", back_populates="stock_records")


class TrendAnalysis(Base):
    """Trend analizi modeli - ürünler için hesaplanan trendleri saklar"""
    __tablename__ = "trend_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    
    trend_direction = Column(String(50), nullable=True)  # "up", "down", "stable"
    weekly_change = Column(Float, nullable=True)  # yüzdesel değişim
    predicted_stockout_days = Column(Integer, nullable=True)  # stok tükenmesine kalan gün
    confidence = Column(Float, default=0.0)  # 0-1 arası güven skoru
    
    computed_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # İlişkiler
    product = relationship("Product", back_populates="trends")


class Alert(Base):
    """Uyarı modeli - kritik stok durumları için bildirim"""
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), nullable=True)  # AI alerts için nullable
    pharmacy_id = Column(String(100), nullable=True)  # Eczane/lokasyon kimliği
    
    alert_type = Column(String(50), nullable=False)  # örn: "low_stock", "trend_risk", "ai_analysis"
    severity = Column(String(20), default="medium")  # "low", "medium", "high"
    payload = Column(JSON, nullable=True)  # Ek veri
    
    is_active = Column(Boolean, default=True)
    acknowledged = Column(Boolean, default=False)
    acknowledged_at = Column(DateTime, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # İlişkiler
    product = relationship("Product", back_populates="alerts")


class Recommendation(Base):
    """Öneri modeli - AI tarafından üretilen tavsiyeler"""
    __tablename__ = "recommendations"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    
    suggested_quantity = Column(Integer, nullable=True)
    reason = Column(Text, nullable=True)
    summary = Column(Text, nullable=True)
    
    generated_at = Column(DateTime, default=datetime.utcnow)
    
    # İlişkiler
    product = relationship("Product", back_populates="recommendations")


class WebhookRegistration(Base):
    """Webhook kayıt modeli"""
    __tablename__ = "webhook_registrations"
    
    id = Column(Integer, primary_key=True, index=True)
    url = Column(String(500), nullable=False)
    event_type = Column(String(50), nullable=False)  # örn: "alert.created", "stock.updated"
    secret = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Patient(Base):
    """Hasta modeli - eczane müşteri kayıtları"""
    __tablename__ = "patients"
    
    id = Column(Integer, primary_key=True, index=True)
    tc_no = Column(String(11), unique=True, index=True, nullable=False)  # TC Kimlik No
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    birth_date = Column(DateTime, nullable=True)
    phone = Column(String(20), nullable=True)
    email = Column(String(255), nullable=True)
    address = Column(Text, nullable=True)
    
    # Sağlık bilgileri (hassas - AI'a gönderilmez)
    blood_type = Column(String(10), nullable=True)  # A Rh+, B Rh-, 0 Rh+ vb.
    chronic_diseases = Column(Text, nullable=True)  # Kronik hastalıklar
    allergies = Column(Text, nullable=True)  # Alerjiler
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # İlişkiler
    prescriptions = relationship("Prescription", back_populates="patient", cascade="all, delete-orphan")


class Prescription(Base):
    """Reçete modeli - doktor reçeteleri"""
    __tablename__ = "prescriptions"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False)
    
    prescription_no = Column(String(50), unique=True, index=True, nullable=False)  # Reçete numarası
    doctor_name = Column(String(200), nullable=False)
    hospital = Column(String(200), nullable=True)
    diagnosis = Column(Text, nullable=True)  # Teşhis (AI'a gönderilmez)
    
    prescription_date = Column(DateTime, default=datetime.utcnow)
    is_fulfilled = Column(Boolean, default=False)  # Reçete karşılandı mı?
    fulfilled_at = Column(DateTime, nullable=True)
    notes = Column(Text, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # İlişkiler
    patient = relationship("Patient", back_populates="prescriptions")
    items = relationship("PrescriptionItem", back_populates="prescription", cascade="all, delete-orphan")


class PrescriptionItem(Base):
    """Reçete kalemi modeli - reçetedeki ilaçlar"""
    __tablename__ = "prescription_items"
    
    id = Column(Integer, primary_key=True, index=True)
    prescription_id = Column(Integer, ForeignKey("prescriptions.id", ondelete="CASCADE"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    
    quantity = Column(Integer, nullable=False)  # İstenilen kutu sayısı
    dosage = Column(String(100), nullable=True)  # Günde 3x1 gibi
    duration_days = Column(Integer, nullable=True)  # Kullanım süresi (gün)
    usage_instructions = Column(Text, nullable=True)  # Kullanım talimatları
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # İlişkiler
    prescription = relationship("Prescription", back_populates="items")
    product = relationship("Product")
