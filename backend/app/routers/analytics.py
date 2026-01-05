"""
ANALİTİK VE TAHMİN API ENDPOINT'LERİ
=====================================
Stok tahminleri, trend analizleri ve grafik verileri için endpoint'ler
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.db.database import get_db
from app.services.prediction_service import (
    get_product_stock_trend,
    get_critical_products,
    get_prescription_trends,
    get_patient_demographics
)

router = APIRouter(tags=["analytics"])


@router.get("/stock-trend/{product_id}")
async def get_stock_trend(
    product_id: int,
    days_back: int = Query(90, description="Kaç günlük geçmiş veri"),
    db: Session = Depends(get_db)
):
    """
    Bir ürünün stok trendini ve gelecek tahminini döndürür
    
    **Grafik için:**
    - `history`: Geçmiş stok verileri (30 gün)
    - `prediction`: Gelecek 7 günün tahmini
    """
    result = get_product_stock_trend(db, product_id, days_back)
    
    if not result:
        return {"error": "Ürün bulunamadı"}
    
    return result


@router.get("/critical-products")
async def get_critical_products_list(
    limit: int = Query(20, description="Kaç ürün döndürülecek"),
    db: Session = Depends(get_db)
):
    """
    En kritik stok seviyesindeki ürünleri döndürür
    
    **Bar chart için:**
    - Stok/Eşik oranı en düşük ürünler
    """
    products = get_critical_products(db, limit)
    
    return {
        "products": products,
        "count": len(products)
    }


@router.get("/prescription-trends")
async def get_prescription_trends_data(
    days_back: int = Query(90, description="Kaç günlük geçmiş"),
    db: Session = Depends(get_db)
):
    """
    Reçete sayılarının günlük trendini döndürür
    
    **Line chart için:**
    - Günlük reçete sayıları
    - Ortalama değer
    """
    trends = get_prescription_trends(db, days_back)
    
    return trends


@router.get("/patient-demographics")
async def get_patient_demographics_data(
    db: Session = Depends(get_db)
):
    """
    Hasta yaş gruplarını döndürür
    
    **Pie chart için:**
    - Yaş grupları dağılımı
    """
    demographics = get_patient_demographics(db)
    
    return demographics


@router.get("/dashboard-summary")
async def get_dashboard_summary(
    db: Session = Depends(get_db)
):
    """
    Dashboard için tüm grafik verilerini tek seferde döndürür
    
    **Tüm grafikler için:**
    - Kritik ürünler (top 10)
    - Reçete trendleri (30 gün)
    - Hasta demografikleri
    """
    
    return {
        "critical_products": get_critical_products(db, limit=20),
        "prescription_trends": get_prescription_trends(db, days_back=90),
        "patient_demographics": get_patient_demographics(db)
    }
