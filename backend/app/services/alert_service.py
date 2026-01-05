import json
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
import redis

from app.db.models import Alert, Product, TrendAnalysis
from app.core.config import settings

# Redis baglantisini dene; olmazsa bellek ici fallback kullan
try:
    redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)
    redis_client.ping()
    REDIS_AVAILABLE = True
except Exception:
    REDIS_AVAILABLE = False
    redis_client = None

# Bellek ici debounce cache
_debounce_cache: Dict[str, float] = {}


def create_or_update_alert(
    db: Session,
    pharmacy_id: str,
    product_id: int,
    alert_type: str,
    severity: str,
    payload: Optional[Dict[str, Any]] = None
) -> Optional[Alert]:
    """Debounce kuralli uyari olustur/guncelle"""
    
    # Debounce anahtari
    debounce_key = f"alert_cool:{pharmacy_id}:{product_id}:{alert_type}"
    debounce_ttl = 6 * 3600  # 6 saat
    
    # Debounce kontrolu
    is_debounced = False
    if REDIS_AVAILABLE and redis_client:
        try:
            if redis_client.exists(debounce_key):
                is_debounced = True
        except Exception:
            pass
    
    if not is_debounced and debounce_key in _debounce_cache:
        if _debounce_cache[debounce_key] > datetime.now(timezone.utc).timestamp():
            is_debounced = True
    
    if is_debounced:
        return None
    
    # Aktif uyari var mi kontrol et, yoksa olustur
    alert = db.query(Alert).filter(
        Alert.product_id == product_id,
        Alert.pharmacy_id == pharmacy_id,
        Alert.alert_type == alert_type,
        Alert.is_active == True
    ).first()
    
    if alert:
        # Mevcut uyarilari guncelle
        alert.severity = severity
        alert.payload = payload
        alert.updated_at = datetime.utcnow()
    else:
        # Yeni uyari olustur
        alert = Alert(
            product_id=product_id,
            pharmacy_id=pharmacy_id,
            alert_type=alert_type,
            severity=severity,
            payload=payload,
            is_active=True,
            acknowledged=False
        )
        db.add(alert)
    
    db.commit()
    db.refresh(alert)
    
    # Debounce suresini ayarla
    debounce_time = datetime.now(timezone.utc) + timedelta(seconds=debounce_ttl)
    if REDIS_AVAILABLE and redis_client:
        try:
            redis_client.setex(debounce_key, debounce_ttl, "1")
        except Exception:
            _debounce_cache[debounce_key] = debounce_time.timestamp()
    else:
        _debounce_cache[debounce_key] = debounce_time.timestamp()
    
    return alert


def acknowledge_alert(db: Session, alert_id: int) -> Optional[Alert]:
    """Uyarinin onay bayragini isle"""
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        return None
    
    alert.acknowledged = True
    alert.acknowledged_at = datetime.utcnow()
    alert.is_active = False
    db.commit()
    db.refresh(alert)
    
    return alert


def get_active_alerts(
    db: Session,
    pharmacy_id: Optional[str] = None,
    alert_type: Optional[str] = None,
    severity: Optional[str] = None
):
    """Filtrelerle aktif uyari listesi getir"""
    query = db.query(Alert).filter(Alert.is_active == True)
    
    if pharmacy_id:
        query = query.filter(Alert.pharmacy_id == pharmacy_id)
    
    if alert_type:
        query = query.filter(Alert.alert_type == alert_type)
    
    if severity:
        query = query.filter(Alert.severity == severity)
    
    return query.order_by(Alert.created_at.desc()).all()


def clear_old_alerts(db: Session, days: int = 30) -> int:
    """Eski pasif uyari kayitlarini sil"""
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    count = db.query(Alert).filter(
        Alert.is_active == False,
        Alert.updated_at < cutoff_date
    ).delete()
    db.commit()
    return count


def auto_resolve_stock_alerts(db: Session, product_id: int, current_stock: int) -> int:
    """Stok güncellendiğinde eşik üzerindeki ürünlerin low_stock uyarılarını otomatik kapat"""
    # Ürünü ve alert_threshold'unu al
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        return 0
    
    # Eğer mevcut stok alert_threshold'un üzerindeyse, aktif low_stock uyarılarını kapat
    if current_stock > product.alert_threshold:
        count = db.query(Alert).filter(
            Alert.product_id == product_id,
            Alert.alert_type == "low_stock",
            Alert.is_active == True
        ).update({
            "is_active": False,
            "acknowledged": True,
            "acknowledged_at": datetime.utcnow()
        })
        db.commit()
        return count
    
    return 0
