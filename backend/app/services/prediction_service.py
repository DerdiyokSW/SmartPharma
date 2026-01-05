"""
STOK TAHMİN SERVİSİ
===================
Geçmiş stok verilerinden gelecek tahminleri üretir.
Linear regression kullanarak basit trend analizi yapar.
"""

from typing import List, Dict, Optional
from datetime import datetime, timedelta
import numpy as np
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.db.models import StockRecord, Product


def predict_stock_trend(stock_history: List[int], days: int = 7) -> List[float]:
    """
    Geçmiş stok verilerinden gelecek tahmini üretir
    
    Args:
        stock_history: Geçmiş stok miktarları
        days: Kaç gün ilerisi tahmin edilecek
        
    Returns:
        Tahmin edilen stok miktarları
    """
    if len(stock_history) < 2:
        # Yetersiz veri, son değeri tekrarla
        last_value = stock_history[-1] if stock_history else 0
        return [max(0, last_value) for _ in range(days)]
    
    try:
        # X: Zaman indeksleri [0, 1, 2, ...]
        X = np.arange(len(stock_history)).reshape(-1, 1)
        y = np.array(stock_history)
        
        # Basit linear regression (sklearn olmadan)
        # y = mx + b formülü
        x_mean = X.mean()
        y_mean = y.mean()
        
        # Slope (m) hesapla
        numerator = ((X.flatten() - x_mean) * (y - y_mean)).sum()
        denominator = ((X.flatten() - x_mean) ** 2).sum()
        
        if denominator == 0:
            # Sabit değer
            return [max(0, y_mean) for _ in range(days)]
        
        m = numerator / denominator
        b = y_mean - m * x_mean
        
        # Gelecek tahminleri
        future_X = np.arange(len(stock_history), len(stock_history) + days)
        predictions = m * future_X + b
        
        # Negatif değerleri 0'a çek
        predictions = np.maximum(predictions, 0)
        
        return predictions.tolist()
        
    except Exception:
        # Hata durumunda son değeri tekrarla
        last_value = stock_history[-1] if stock_history else 0
        return [max(0, last_value) for _ in range(days)]


def get_product_stock_trend(
    db: Session,
    product_id: int,
    days_back: int = 30
) -> Dict:
    """
    Bir ürünün stok trendini ve tahminini döndürür
    
    Args:
        db: Database session
        product_id: Ürün ID
        days_back: Kaç günlük geçmiş veri
        
    Returns:
        {
            "product_name": str,
            "current_stock": int,
            "alert_threshold": int,
            "history": [{"date": str, "stock": int}, ...],
            "prediction": [{"date": str, "stock": float}, ...]
        }
    """
    # Ürünü getir
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        return None
    
    # Stok geçmişini getir
    cutoff_date = datetime.now() - timedelta(days=days_back)
    
    stock_records = db.query(StockRecord).filter(
        StockRecord.product_id == product_id,
        StockRecord.timestamp >= cutoff_date
    ).order_by(StockRecord.timestamp).all()
    
    # Günlük agregatlar (günlük toplam stok)
    daily_stocks = {}
    running_total = 0
    
    # Tüm kayıtları tarih sırasına göre işle ve kümülatif toplamı hesapla
    for record in stock_records:
        date_key = record.timestamp.date().isoformat()
        running_total += record.quantity
        daily_stocks[date_key] = running_total
    
    # Tarih sıralı liste
    sorted_dates = sorted(daily_stocks.keys())
    history = [
        {"date": date, "stock": daily_stocks[date]}
        for date in sorted_dates
    ]
    
    # Mevcut stok (tüm kayıtların toplamı)
    current_stock_result = db.execute(
        text("SELECT COALESCE(SUM(quantity), 0) FROM stock_records WHERE product_id = :product_id"),
        {"product_id": product_id}
    ).scalar()
    current_stock = current_stock_result or 0
    
    # Tahmin üret (7 gün)
    stock_values = [daily_stocks[date] for date in sorted_dates]
    predictions = predict_stock_trend(stock_values, days=7)
    
    # Tahmin tarihlerini oluştur
    last_date = datetime.fromisoformat(sorted_dates[-1]) if sorted_dates else datetime.now().date()
    prediction_data = [
        {
            "date": (last_date + timedelta(days=i+1)).isoformat(),
            "stock": round(pred, 1)
        }
        for i, pred in enumerate(predictions)
    ]
    
    return {
        "product_id": product_id,
        "product_name": product.name,
        "barcode": product.barcode,
        "current_stock": current_stock,
        "alert_threshold": product.alert_threshold,
        "history": history[-30:],  # Son 30 gün
        "prediction": prediction_data
    }


def get_critical_products(db: Session, limit: int = 10) -> List[Dict]:
    """
    En kritik (stok/eşik oranı en düşük) ürünleri döndürür
    
    Args:
        db: Database session
        limit: Kaç ürün döndürülecek
        
    Returns:
        [{"product_id", "name", "current_stock", "alert_threshold", "ratio"}, ...]
    """
    query = text("""
        WITH total_stocks AS (
            SELECT 
                product_id,
                COALESCE(SUM(quantity), 0) as total_stock
            FROM stock_records
            GROUP BY product_id
        )
        SELECT 
            p.id,
            p.name,
            p.barcode,
            p.alert_threshold,
            COALESCE(ts.total_stock, 0) as current_stock,
            CASE 
                WHEN p.alert_threshold > 0 
                THEN COALESCE(ts.total_stock, 0)::float / p.alert_threshold 
                ELSE 0 
            END as ratio
        FROM products p
        LEFT JOIN total_stocks ts ON ts.product_id = p.id
        WHERE COALESCE(ts.total_stock, 0) <= p.alert_threshold
        ORDER BY ratio ASC, current_stock ASC
        LIMIT :limit
    """)
    
    results = db.execute(query, {"limit": limit}).fetchall()
    
    return [
        {
            "product_id": row[0],
            "name": row[1],
            "barcode": row[2],
            "alert_threshold": row[3],
            "current_stock": row[4],
            "ratio": round(row[5], 2)
        }
        for row in results
    ]


def get_prescription_trends(db: Session, days_back: int = 30) -> Dict:
    """
    Reçete trendlerini döndürür
    
    Args:
        db: Database session
        days_back: Kaç günlük geçmiş
        
    Returns:
        {
            "daily_counts": [{"date": str, "count": int}, ...],
            "total": int,
            "avg_per_day": float
        }
    """
    cutoff_date = datetime.now() - timedelta(days=days_back)
    
    query = text("""
        SELECT 
            DATE(prescription_date) as date,
            COUNT(*) as count
        FROM prescriptions
        WHERE prescription_date >= :cutoff_date
        GROUP BY DATE(prescription_date)
        ORDER BY date
    """)
    
    results = db.execute(query, {"cutoff_date": cutoff_date}).fetchall()
    
    daily_counts = [
        {"date": row[0].isoformat(), "count": row[1]}
        for row in results
    ]
    
    total = sum(item["count"] for item in daily_counts)
    avg_per_day = total / len(daily_counts) if daily_counts else 0
    
    return {
        "daily_counts": daily_counts,
        "total": total,
        "avg_per_day": round(avg_per_day, 1)
    }


def get_patient_demographics(db: Session) -> Dict:
    """
    Hasta demografik verilerini döndürür
    
    Returns:
        {
            "age_groups": [{"range": str, "count": int}, ...],
            "total": int
        }
    """
    query = text("""
        SELECT 
            CASE 
                WHEN EXTRACT(YEAR FROM AGE(birth_date)) < 18 THEN '0-17'
                WHEN EXTRACT(YEAR FROM AGE(birth_date)) < 30 THEN '18-29'
                WHEN EXTRACT(YEAR FROM AGE(birth_date)) < 45 THEN '30-44'
                WHEN EXTRACT(YEAR FROM AGE(birth_date)) < 60 THEN '45-59'
                ELSE '60+'
            END as age_group,
            COUNT(*) as count
        FROM patients
        GROUP BY age_group
        ORDER BY age_group
    """)
    
    results = db.execute(query).fetchall()
    
    age_groups = [
        {"range": row[0], "count": row[1]}
        for row in results
    ]
    
    total = sum(item["count"] for item in age_groups)
    
    return {
        "age_groups": age_groups,
        "total": total
    }
