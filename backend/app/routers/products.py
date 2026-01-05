from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import Product
from app.routers.auth import get_current_user
from app.routers.schemas import ProductCreate, ProductUpdate, ProductResponse

router = APIRouter(tags=["products"])


@router.post("", response_model=ProductResponse, status_code=status.HTTP_200_OK)
async def create_product(product: ProductCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    """Yeni ürün oluştur"""
    # Barkod zaten var mı kontrol et
    existing = db.query(Product).filter(Product.barcode == product.barcode).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Barkod {product.barcode} zaten kayıtlı"
        )
    
    db_product = Product(
        barcode=product.barcode,
        name=product.name,
        category=product.category,
        unit_price=product.unit_price,
        alert_threshold=product.alert_threshold
    )
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product


@router.get("", response_model=List[ProductResponse])
async def list_products(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Tüm ürünleri listele"""
    from sqlalchemy import text
    from app.db.models import StockRecord
    
    # En son stoğu değişen ürünleri önce getir
    subquery = db.query(
        StockRecord.product_id,
        StockRecord.timestamp
    ).distinct(StockRecord.product_id).order_by(
        StockRecord.product_id,
        StockRecord.timestamp.desc()
    ).subquery()
    
    products = db.query(Product).outerjoin(
        subquery, Product.id == subquery.c.product_id
    ).order_by(
        subquery.c.timestamp.desc().nullslast()
    ).offset(skip).limit(limit).all()
    
    # Her ürün için güncel stoku çek (TÜM kayıtların TOPLAMI)
    result = []
    for product in products:
        stock_result = db.execute(
            text("""
                SELECT COALESCE(SUM(quantity), 0) as total_stock
                FROM stock_records 
                WHERE product_id = :product_id
            """),
            {"product_id": product.id}
        ).first()
        
        product_dict = {
            "id": product.id,
            "barcode": product.barcode,
            "name": product.name,
            "category": product.category,
            "unit_price": product.unit_price,
            "alert_threshold": product.alert_threshold,
            "current_stock": stock_result[0] if stock_result else 0
        }
        result.append(product_dict)
    
    return result


@router.get("/{barcode}", response_model=ProductResponse)
async def get_product_by_barcode(barcode: str, db: Session = Depends(get_db)):
    """Barkoda göre ürünü getir"""
    product = db.query(Product).filter(Product.barcode == barcode).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Barkod {barcode} ile ürün bulunamadı"
        )
    return product


@router.put("/{product_identifier}", response_model=ProductResponse)
async def update_product(
    product_identifier: str,
    product_update: ProductUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Ürünü id ya da barkoda göre güncelle"""
    product = None
    if product_identifier.isdigit():
        product = db.query(Product).filter(Product.id == int(product_identifier)).first()
    if not product:
        product = db.query(Product).filter(Product.barcode == product_identifier).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    update_data = product_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(product, field, value)
    
    db.commit()
    db.refresh(product)
    return product


@router.delete("/{product_identifier}", status_code=status.HTTP_200_OK)
async def delete_product(product_identifier: str, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    """Ürünü id ya da barkoda göre sil"""
    product = None
    if product_identifier.isdigit():
        product = db.query(Product).filter(Product.id == int(product_identifier)).first()
    if not product:
        product = db.query(Product).filter(Product.barcode == product_identifier).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    db.delete(product)
    db.commit()
