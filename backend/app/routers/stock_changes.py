"""
Stok Değişim Analizi Endpoint
Stok hareketlerini ve değişimleri analiz eder
"""

from typing import List, Optional
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.db.database import get_db
from app.routers.auth import get_current_user
from pydantic import BaseModel


router = APIRouter(tags=["stock-changes"])


class StockChange(BaseModel):
    """Stok değişim modeli"""
    timestamp: datetime
    product_id: int
    product_name: str
    old_quantity: int
    new_quantity: int
    change: int
    source: str
    percentage_change: float


class StockChangeSummary(BaseModel):
    """Stok değişim özeti"""
    product_id: int
    product_name: str
    total_changes: int
    total_decrease: int
    total_increase: int
    net_change: int
    avg_daily_change: float
    current_stock: int
    days_until_stockout: Optional[float]


@router.get("/recent", response_model=List[StockChange])
async def get_recent_stock_changes(
    days: int = Query(default=7, ge=1, le=90),
    limit: int = Query(default=100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Son X gündeki stok değişimlerini getir
    
    - days: Kaç günlük geçmiş (1-90)
    - limit: Maksimum kayıt sayısı
    """
    since_date = datetime.utcnow() - timedelta(days=days)
    
    query = text("""
        WITH stock_changes AS (
            SELECT 
                sr.timestamp,
                sr.product_id,
                p.name as product_name,
                sr.quantity as new_quantity,
                LAG(sr.quantity) OVER (PARTITION BY sr.product_id ORDER BY sr.timestamp) as old_quantity,
                sr.source
            FROM stock_records sr
            JOIN products p ON sr.product_id = p.id
            WHERE sr.timestamp >= :since_date
        )
        SELECT 
            timestamp,
            product_id,
            product_name,
            COALESCE(old_quantity, new_quantity) as old_quantity,
            new_quantity,
            new_quantity - COALESCE(old_quantity, new_quantity) as change,
            source,
            CASE 
                WHEN old_quantity > 0 THEN 
                    ((new_quantity::float - old_quantity::float) / old_quantity::float) * 100
                ELSE 0 
            END as percentage_change
        FROM stock_changes
        WHERE old_quantity IS NOT NULL
        ORDER BY timestamp DESC
        LIMIT :limit
    """)
    
    result = db.execute(query, {"since_date": since_date, "limit": limit})
    
    changes = []
    for row in result:
        changes.append(StockChange(
            timestamp=row.timestamp,
            product_id=row.product_id,
            product_name=row.product_name,
            old_quantity=row.old_quantity,
            new_quantity=row.new_quantity,
            change=row.change,
            source=row.source,
            percentage_change=row.percentage_change
        ))
    
    return changes


@router.get("/summary", response_model=List[StockChangeSummary])
async def get_stock_change_summary(
    days: int = Query(default=30, ge=1, le=90),
    only_critical: bool = Query(default=False),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Ürün bazında stok değişim özeti
    
    - days: Analiz periyodu (1-90 gün)
    - only_critical: Sadece kritik ürünler (stok < eşik)
    """
    since_date = datetime.utcnow() - timedelta(days=days)
    
    query = text("""
        WITH stock_changes AS (
            SELECT 
                sr.product_id,
                p.name as product_name,
                p.alert_threshold,
                sr.quantity as new_quantity,
                LAG(sr.quantity) OVER (PARTITION BY sr.product_id ORDER BY sr.timestamp) as old_quantity,
                sr.timestamp
            FROM stock_records sr
            JOIN products p ON sr.product_id = p.id
            WHERE sr.timestamp >= :since_date
        ),
        latest_stock AS (
            SELECT DISTINCT ON (product_id)
                product_id,
                quantity as current_stock
            FROM stock_records
            ORDER BY product_id, timestamp DESC
        ),
        change_stats AS (
            SELECT 
                product_id,
                product_name,
                alert_threshold,
                COUNT(*) - 1 as total_changes,
                SUM(CASE WHEN (new_quantity - old_quantity) < 0 THEN (new_quantity - old_quantity) ELSE 0 END) as total_decrease,
                SUM(CASE WHEN (new_quantity - old_quantity) > 0 THEN (new_quantity - old_quantity) ELSE 0 END) as total_increase,
                SUM(new_quantity - COALESCE(old_quantity, 0)) as net_change,
                AVG(new_quantity - COALESCE(old_quantity, 0)) as avg_daily_change
            FROM stock_changes
            WHERE old_quantity IS NOT NULL
            GROUP BY product_id, product_name, alert_threshold
        )
        SELECT 
            cs.product_id,
            cs.product_name,
            cs.total_changes,
            COALESCE(cs.total_decrease, 0) as total_decrease,
            COALESCE(cs.total_increase, 0) as total_increase,
            COALESCE(cs.net_change, 0) as net_change,
            COALESCE(cs.avg_daily_change, 0) as avg_daily_change,
            ls.current_stock,
            CASE 
                WHEN cs.avg_daily_change < 0 THEN 
                    CAST(-ls.current_stock::float / cs.avg_daily_change AS NUMERIC)
                ELSE NULL 
            END as days_until_stockout,
            cs.alert_threshold
        FROM change_stats cs
        JOIN latest_stock ls ON cs.product_id = ls.product_id
        WHERE (:only_critical = false OR ls.current_stock <= cs.alert_threshold)
        ORDER BY cs.total_changes DESC
        LIMIT 100
    """)
    
    result = db.execute(query, {
        "since_date": since_date,
        "only_critical": only_critical
    })
    
    summaries = []
    for row in result:
        summaries.append(StockChangeSummary(
            product_id=row.product_id,
            product_name=row.product_name,
            total_changes=row.total_changes,
            total_decrease=row.total_decrease,
            total_increase=row.total_increase,
            net_change=row.net_change,
            avg_daily_change=float(row.avg_daily_change),
            current_stock=row.current_stock,
            days_until_stockout=float(row.days_until_stockout) if row.days_until_stockout else None
        ))
    
    return summaries


@router.get("/product/{product_id}", response_model=List[StockChange])
async def get_product_stock_history(
    product_id: int,
    days: int = Query(default=30, ge=1, le=365),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Belirli bir ürünün stok geçmişini getir
    """
    since_date = datetime.utcnow() - timedelta(days=days)
    
    query = text("""
        WITH stock_changes AS (
            SELECT 
                sr.timestamp,
                sr.product_id,
                p.name as product_name,
                sr.quantity as new_quantity,
                LAG(sr.quantity) OVER (ORDER BY sr.timestamp) as old_quantity,
                sr.source
            FROM stock_records sr
            JOIN products p ON sr.product_id = p.id
            WHERE sr.product_id = :product_id
                AND sr.timestamp >= :since_date
        )
        SELECT 
            timestamp,
            product_id,
            product_name,
            COALESCE(old_quantity, new_quantity) as old_quantity,
            new_quantity,
            new_quantity - COALESCE(old_quantity, new_quantity) as change,
            source,
            CASE 
                WHEN old_quantity > 0 THEN 
                    ((new_quantity::float - old_quantity::float) / old_quantity::float) * 100
                ELSE 0 
            END as percentage_change
        FROM stock_changes
        ORDER BY timestamp ASC
    """)
    
    result = db.execute(query, {
        "product_id": product_id,
        "since_date": since_date
    })
    
    changes = []
    for row in result:
        changes.append(StockChange(
            timestamp=row.timestamp,
            product_id=row.product_id,
            product_name=row.product_name,
            old_quantity=row.old_quantity,
            new_quantity=row.new_quantity,
            change=row.change,
            source=row.source,
            percentage_change=row.percentage_change
        ))
    
    return changes
