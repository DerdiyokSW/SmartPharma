from typing import List, Optional
from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, text

from app.db.database import get_db
from app.db.models import StockRecord, Product, TrendAnalysis, Patient, Prescription
from app.routers.auth import get_current_user
from app.services.ai_service import get_summary_cached, generate_ai_analysis

router = APIRouter(tags=["ai"])


class GeneralAnalysisRequest(BaseModel):
    """Genel AI analiz isteği"""
    question: str


class GeneralAnalysisResponse(BaseModel):
    """Genel AI analiz yanıtı"""
    summary: str
    stats: dict


class SummaryRequest(BaseModel):
    """AI özet isteği"""
    product_barcode: str
    use_llm: bool = False  # Use OpenAI GPT if available


class SummaryResponse(BaseModel):
    """AI özet yanıtı"""
    product_name: str
    current_stock: int
    summary: str
    trend_direction: Optional[str] = None
    weekly_change: Optional[float] = None


@router.post("/product-summary", response_model=SummaryResponse)
async def generate_product_summary(
    request: SummaryRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Bir ürün için AI özet üret (ürün bazlı)"""
    
    # Barkoda göre ürünü bul
    product = db.query(Product).filter(Product.barcode == request.product_barcode).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product with barcode {request.product_barcode} not found"
        )
    
    # Stok geçmişini getir (son 30 gün, günlük agregalar)
    stock_records = db.query(StockRecord).filter(
        StockRecord.product_id == product.id
    ).order_by(StockRecord.timestamp).all()
    
    stock_history = [record.quantity for record in stock_records[-30:]]
    current_stock = sum(stock_history) if stock_history else 0
    
    # Trend varsa çek
    trend = db.query(TrendAnalysis).filter(
        TrendAnalysis.product_id == product.id
    ).order_by(TrendAnalysis.updated_at.desc()).first()
    
    trend_direction = trend.trend_direction if trend else None
    weekly_change = trend.weekly_change if trend else None
    
    # Özet üret (cache'li)
    summary = get_summary_cached(
        product.name,
        stock_history,
        trend_direction,
        weekly_change,
        use_llm=request.use_llm
    )
    
    return {
        "product_name": product.name,
        "current_stock": current_stock,
        "summary": summary,
        "trend_direction": trend_direction,
        "weekly_change": weekly_change
    }


@router.post("/summary", response_model=GeneralAnalysisResponse)
async def generate_general_summary(
    request: GeneralAnalysisRequest,
    db: Session = Depends(get_db)
):
    """Genel eczane analizi - auth gereksiz (GET mantığı)"""
    
    # İstatistikleri topla
    patient_count = db.query(Patient).count()
    product_count = db.query(Product).count()
    prescription_count = db.query(Prescription).count()
    
    # Kritik stok sayısı
    critical_products = db.execute(text("""
        SELECT COUNT(DISTINCT p.id)
        FROM products p
        LEFT JOIN LATERAL (
            SELECT quantity
            FROM stock_records sr
            WHERE sr.product_id = p.id
            ORDER BY sr.timestamp DESC
            LIMIT 1
        ) latest_stock ON true
        WHERE latest_stock.quantity <= p.alert_threshold
    """)).scalar()
    
    stats = {
        "patients": patient_count,
        "products": product_count,
        "prescriptions": prescription_count,
        "critical_products": critical_products or 0
    }
    
    # AI analizi üret
    try:
        summary = generate_ai_analysis(
            question=request.question,
            stats=stats,
            db=db
        )
    except Exception as e:
        summary = f"Analiz yapılamadı. Henüz yeterli veri yok veya AI servis kullanılamıyor. İstatistikler: {patient_count} hasta, {product_count} ürün, {prescription_count} reçete."
    
    return {
        "summary": summary,
        "stats": stats
    }

