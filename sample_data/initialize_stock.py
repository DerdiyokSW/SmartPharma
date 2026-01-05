#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tüm ürünler için başlangıç stoğu oluştur
"""

import sys
from pathlib import Path

# Proje kök dizinini sys.path'e ekle
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy.orm import Session
from app.db.database import SessionLocal
from app.db.models import Product, StockRecord
from datetime import datetime
import random


def initialize_stock(db: Session):
    """Tüm ürünlere başlangıç stoğu ekle"""
    print("=" * 60)
    print("📦 BAŞLANGIÇ STOKLARI OLUŞTURULUYOR")
    print("=" * 60)
    
    products = db.query(Product).all()
    
    for product in products:
        # Mevcut stok kaydını kontrol et
        existing_stock = db.query(StockRecord).filter(
            StockRecord.product_id == product.id
        ).first()
        
        if existing_stock:
            continue
        
        # Her ürün için rastgele başlangıç stoğu (alert_threshold'un 3-10 katı)
        initial_stock = random.randint(
            product.alert_threshold * 3,
            product.alert_threshold * 10
        )
        
        stock_record = StockRecord(
            product_id=product.id,
            quantity=initial_stock,
            source="initial_stock",
            timestamp=datetime.utcnow()
        )
        db.add(stock_record)
        
        if len(products) <= 50 or product.id % 10 == 0:
            print(f"  ✓ {product.name}: {initial_stock} adet")
    
    db.commit()
    
    print(f"\n{'='*60}")
    print(f"✅ {len(products)} ürün için başlangıç stoğu oluşturuldu")
    print(f"{'='*60}")


def main():
    db: Session = SessionLocal()
    
    try:
        initialize_stock(db)
        
    except Exception as e:
        print(f"\n❌ Hata: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
