from typing import List, Optional
from pydantic import BaseModel, field_serializer
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.db.database import get_db
from app.db.models import Alert, Product
from app.routers.auth import get_current_user
from app.services.alert_service import acknowledge_alert, get_active_alerts

router = APIRouter(tags=["alerts"])


class AlertResponse(BaseModel):
    """Uyarı yanıt şeması"""
    id: int
    product_id: Optional[int] = None
    pharmacy_id: Optional[str]
    alert_type: str
    severity: str
    payload: Optional[dict]
    is_active: bool
    acknowledged: bool
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    acknowledged_at: Optional[datetime] = None
    
    @field_serializer('created_at', 'updated_at', 'acknowledged_at')
    def serialize_datetime(self, dt: datetime, _info):
        return dt.isoformat() if dt else None
    
    class Config:
        from_attributes = True


@router.get("", response_model=List[AlertResponse])
async def list_alerts(
    pharmacy_id: Optional[str] = None,
    alert_type: Optional[str] = None,
    severity: Optional[str] = None,
    active_only: bool = True,
    db: Session = Depends(get_db)
):
    """Uyarıları o anki stok durumuna göre dinamik olarak üret (DB'ye kaydetme)"""
    
    # Tüm ürünlerin güncel stoklarını hesapla
    query = text("""
        SELECT 
            p.id as product_id,
            p.name as product_name,
            p.alert_threshold,
            COALESCE(SUM(sr.quantity), 0) as current_stock
        FROM products p
        LEFT JOIN stock_records sr ON p.id = sr.product_id
        GROUP BY p.id, p.name, p.alert_threshold
        ORDER BY current_stock ASC
    """)
    
    results = db.execute(query).fetchall()
    
    # Dinamik uyarılar oluştur
    dynamic_alerts = []
    alert_id_counter = 1
    
    for row in results:
        product_id = row.product_id
        product_name = row.product_name
        alert_threshold = row.alert_threshold
        current_stock = row.current_stock
        
        # Stok kritik seviyenin altındaysa uyarı oluştur
        if current_stock <= alert_threshold:
            # Severity belirle
            if current_stock == 0:
                severity_level = "high"
                message = f"{product_name} stoğu tükendi!"
            elif current_stock <= alert_threshold / 2:
                severity_level = "high"
                message = f"{product_name} stoğu çok düşük: {current_stock} adet"
            else:
                severity_level = "medium"
                message = f"{product_name} stoğu kritik seviyede: {current_stock} adet"
            
            # Filtre uygula
            if alert_type and alert_type != "low_stock":
                continue
            if severity and severity != severity_level:
                continue
            
            # AlertResponse objesi oluştur
            alert = AlertResponse(
                id=alert_id_counter,
                product_id=product_id,
                pharmacy_id=pharmacy_id or "default",
                alert_type="low_stock",
                severity=severity_level,
                payload={
                    "product_name": product_name,
                    "current_stock": current_stock,
                    "threshold": alert_threshold,
                    "message": message
                },
                is_active=True,
                acknowledged=False,
                created_at=datetime.now(),
                updated_at=datetime.now(),
                acknowledged_at=None
            )
            dynamic_alerts.append(alert)
            alert_id_counter += 1
    
    return dynamic_alerts


@router.post("/{alert_id}/ack", response_model=AlertResponse)
async def acknowledge_alert_endpoint(
    alert_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Bir uyarıyı onayla (pasif hale getir)"""
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Uyarı bulunamadı"
        )
    
    alert = acknowledge_alert(db, alert_id)
    return alert


@router.get("/{alert_id}", response_model=AlertResponse)
async def get_alert(alert_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    """Tekil uyarıyı getir"""
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Uyarı bulunamadı"
        )
    return alert
