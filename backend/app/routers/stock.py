from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.db.database import get_db
from app.db.models import Product, StockRecord
from app.routers.auth import get_current_user
from app.routers.schemas import StockRecordCreate, StockStatusResponse, StockRecordResponse
from app.services.idempotency import hash_request, save_idempotent_request, get_cached_response
from app.services.alert_service import auto_resolve_stock_alerts

router = APIRouter(tags=["stock"])


@router.post("/update", status_code=status.HTTP_200_OK)
async def update_stock(
    stock_data: StockRecordCreate,
    db: Session = Depends(get_db),
    idempotency_key: Optional[str] = Header(None),
    current_user=Depends(get_current_user)
):
    """Bir ürünün stokunu idempotent destekle güncelle"""
    # İdempotent çağrıysa aynı isteği tekrarda cache'ten döndür
    if idempotency_key:
        request_hash = hash_request(stock_data.model_dump())
        cached_response = get_cached_response(idempotency_key, request_hash)
        if cached_response:
            return cached_response
    
    # Barkoda göre ürünü bul
    product = db.query(Product).filter(Product.barcode == stock_data.product_barcode).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Barkod {stock_data.product_barcode} ile ürün bulunamadı"
        )
    
    # Stok kaydını oluştur
    stock_record = StockRecord(
        product_id=product.id,
        quantity=stock_data.quantity,
        source=stock_data.source
    )
    db.add(stock_record)
    db.commit()
    db.refresh(stock_record)
    
    # Güncel toplam miktarı hesapla
    total_quantity = db.query(func.sum(StockRecord.quantity)).filter(
        StockRecord.product_id == product.id
    ).scalar() or 0
    
    # Stok güncellendiğinde uyarıları otomatik çöz
    auto_resolve_stock_alerts(db, product.id, total_quantity)
    
    response = {
        "id": stock_record.id,
        "product_id": product.id,
        "product_barcode": product.barcode,
        "quantity": stock_data.quantity,
        "source": stock_data.source,
        "total_quantity": total_quantity,
        "message": "Stok başarıyla güncellendi"
    }
    
    # İdempotent çağrıysa yanıtı kaydet
    if idempotency_key:
        request_hash = hash_request(stock_data.model_dump())
        save_idempotent_request(idempotency_key, request_hash, response)
    
    return response


@router.get("/{barcode}", response_model=StockStatusResponse)
async def get_stock_status(barcode: str, db: Session = Depends(get_db)):
    """Bir ürün için stok durumunu getir"""
    # Barkoda göre ürünü bul
    product = db.query(Product).filter(Product.barcode == barcode).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Barkod {barcode} ile ürün bulunamadı"
        )
    
    # Güncel toplam miktarı hesapla
    current_quantity = db.query(func.sum(StockRecord.quantity)).filter(
        StockRecord.product_id == product.id
    ).scalar() or 0
    
    # Son 20 stok kaydını getir
    recent_records = db.query(StockRecord).filter(
        StockRecord.product_id == product.id
    ).order_by(StockRecord.timestamp.desc()).limit(20).all()
    
    return {
        "barcode": product.barcode,
        "product_name": product.name,
        "current_quantity": current_quantity,
        "total_quantity": current_quantity,
        "alert_threshold": product.alert_threshold,
        "recent_records": [
            {
                "id": record.id,
                "product_id": record.product_id,
                "quantity": record.quantity,
                "source": record.source
            }
            for record in reversed(recent_records)
        ]
    }
