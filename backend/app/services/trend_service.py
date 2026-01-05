import json
from typing import Optional, Dict, Any, Tuple
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from sqlalchemy import func
import redis
import numpy as np

from app.db.models import StockRecord, Product
from app.core.config import settings

# Redis bağlantısı kurmayı dene
try:
    redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)
    redis_client.ping()
    REDIS_AVAILABLE = True
except Exception:
    REDIS_AVAILABLE = False
    redis_client = None

# Bellek içi önbelllek
_memory_cache: Dict[str, Dict[str, Any]] = {}


def compute_trend(db: Session, product_id: int) -> Dict[str, Any]:
    """Bir ürün için trend analizi hesapla"""
    
    # Son 30 gündeki stok kayıtlarını çek
    thirty_days_ago = datetime.now(timezone.utc) - timedelta(days=30)
    records = db.query(StockRecord).filter(
        StockRecord.product_id == product_id,
        StockRecord.timestamp >= thirty_days_ago
    ).order_by(StockRecord.timestamp).all()
    
    if not records or len(records) < 2:
        return {
            "trend_direction": "unknown",
            "weekly_change": 0.0,
            "predicted_stockout_days": None,
            "confidence": 0.0
        }
    
    # Miktar ve zaman bilgilerini ayıkla
    quantities = [r.quantity for r in records]
    timestamps = [r.timestamp for r in records]
    
    # Haftalık değişimi yüzde olarak hesapla
    total_quantity = sum(quantities)
    weekly_change = ((quantities[-1] - quantities[0]) / max(abs(quantities[0]), 1)) * 100
    
    # Doğrusal regresyonla trend yönünü hesapla
    x = np.arange(len(quantities))
    y = np.array(quantities)
    
    # Basit doğrusal regresyon
    if len(quantities) > 1:
        slope, intercept = np.polyfit(x, y, 1)
    else:
        slope = 0
    
    # Trend yönünü belirle
    if slope < -5:
        trend_direction = "down"
    elif slope > 5:
        trend_direction = "up"
    else:
        trend_direction = "stable"
    
    # Stok tükenme gününü tahmin et
    predicted_stockout_days = None
    if slope < -1 and total_quantity > 0:
        predicted_stockout_days = max(0, int(-total_quantity / slope))
    
    # Güven skorunu (0-1) hesapla
    confidence = min(1.0, len(records) / 30.0)
    
    return {
        "trend_direction": trend_direction,
        "weekly_change": float(weekly_change),
        "predicted_stockout_days": predicted_stockout_days,
        "confidence": float(confidence)
    }


def compute_trend_cached(db: Session, product_id: int, ttl_seconds: int = 60) -> Dict[str, Any]:
    """Önbellekli trend hesaplama (varsayılan 60 sn)"""
    cache_key = f"trend:{product_id}"
    
    # Redis önbelleğini kontrol et
    if REDIS_AVAILABLE and redis_client:
        try:
            cached = redis_client.get(cache_key)
            if cached:
                return json.loads(cached)
        except Exception:
            pass
    
    # Bellek önbelleğini kontrol et
    if cache_key in _memory_cache:
        cached_data = _memory_cache[cache_key]
        if cached_data.get("expires_at", 0) > datetime.now(timezone.utc).timestamp():
            return cached_data.get("data", {})
    
    # Trend hesapla
    trend_data = compute_trend(db, product_id)
    
    # Önbelleğe yaz
    cache_data = {
        "data": trend_data,
        "expires_at": (datetime.now(timezone.utc) + timedelta(seconds=ttl_seconds)).timestamp()
    }
    
    if REDIS_AVAILABLE and redis_client:
        try:
            redis_client.setex(
                cache_key,
                ttl_seconds,
                json.dumps(trend_data)
            )
        except Exception:
            _memory_cache[cache_key] = cache_data
    else:
        _memory_cache[cache_key] = cache_data
    
    return trend_data


def clear_trend_cache(product_id: int) -> None:
    """Clear trend cache for a product"""
    cache_key = f"trend:{product_id}"
    
    if REDIS_AVAILABLE and redis_client:
        try:
            redis_client.delete(cache_key)
        except Exception:
            pass
    
    if cache_key in _memory_cache:
        del _memory_cache[cache_key]
