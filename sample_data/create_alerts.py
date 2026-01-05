#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Uyarı oluşturmak için bazı ürünlerin stoklarını düşür
"""

import sys
from pathlib import Path

# Proje kök dizinini sys.path'e ekle
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy.orm import Session
from app.db.database import SessionLocal
from app.db.models import Product, StockRecord, Alert
from datetime import datetime
import random


def create_low_stock_alerts(db: Session):
    """Bazı ürünlerin stoğunu düşür ve otomatik uyarı oluştur"""
    print("=" * 60)
    print("🚨 UYARI OLUŞTURMA - Stok Seviyelerini Düşürme")
    print("=" * 60)
    
    # Rastgele 20 ürün seç
    products = db.query(Product).limit(100).all()
    selected_products = random.sample(products, min(20, len(products)))
    
    alerts_created = 0
    stocks_updated = 0
    
    for product in selected_products:
        # Mevcut stok seviyesini al
        latest_stock = db.query(StockRecord).filter(
            StockRecord.product_id == product.id
        ).order_by(StockRecord.timestamp.desc()).first()
        
        if not latest_stock:
            continue
            
        current_stock = latest_stock.quantity
        alert_threshold = product.alert_threshold
        
        # Stoku alert_threshold'un altına düşür
        new_stock = random.randint(0, alert_threshold - 1)
        
        # Yeni stok kaydı
        stock_record = StockRecord(
            product_id=product.id,
            quantity=new_stock - current_stock,  # Değişim miktarı
            source="adjustment",
            timestamp=datetime.utcnow()
        )
        db.add(stock_record)
        stocks_updated += 1
        
        # Uyarı oluştur
        severity = "high" if new_stock <= alert_threshold * 0.3 else \
                   "medium" if new_stock <= alert_threshold * 0.6 else "low"
        
        alert = Alert(
            product_id=product.id,
            alert_type="low_stock",
            severity=severity,
            payload={
                "current_stock": new_stock,
                "alert_threshold": alert_threshold,
                "product_name": product.name,
                "message": f"{product.name} stoğu kritik seviyede! Mevcut: {new_stock}, Eşik: {alert_threshold}"
            },
            is_active=True,
            acknowledged=False
        )
        db.add(alert)
        alerts_created += 1
        
        print(f"  🚨 {product.name}")
        print(f"     Eski Stok: {current_stock} → Yeni Stok: {new_stock} (Eşik: {alert_threshold})")
        print(f"     Ciddiyet: {severity.upper()}")
    
    db.commit()
    
    print(f"\n{'='*60}")
    print(f"✅ UYARI OLUŞTURMA TAMAMLANDI")
    print(f"{'='*60}")
    print(f"📦 {stocks_updated} stok kaydı güncellendi")
    print(f"🚨 {alerts_created} uyarı oluşturuldu")
    print(f"\n💡 Şimdi Dashboard'da uyarıları görebilirsiniz!")


def create_expiring_alerts(db: Session):
    """Yaklaşan son kullanma tarihi uyarıları oluştur"""
    print("\n" + "=" * 60)
    print("📅 SON KULLANMA TARİHİ UYARILARI")
    print("=" * 60)
    
    products = db.query(Product).limit(50).all()
    selected_products = random.sample(products, min(10, len(products)))
    
    alerts_created = 0
    
    for product in selected_products:
        alert = Alert(
            product_id=product.id,
            alert_type="expiring_soon",
            severity="medium",
            payload={
                "product_name": product.name,
                "expiry_date": "2026-02-15",
                "days_remaining": random.randint(15, 45),
                "message": f"{product.name} yakında son kullanma tarihine yaklaşıyor"
            },
            is_active=True,
            acknowledged=False
        )
        db.add(alert)
        alerts_created += 1
        print(f"  📅 {product.name} - Son kullanma tarihi yaklaşıyor")
    
    db.commit()
    print(f"\n✅ {alerts_created} son kullanma tarihi uyarısı oluşturuldu")


def create_demand_spike_alerts(db: Session):
    """Talep artışı uyarıları oluştur"""
    print("\n" + "=" * 60)
    print("📈 TALEP ARTIŞI UYARILARI")
    print("=" * 60)
    
    products = db.query(Product).limit(50).all()
    selected_products = random.sample(products, min(5, len(products)))
    
    alerts_created = 0
    
    for product in selected_products:
        spike_percentage = random.randint(50, 200)
        alert = Alert(
            product_id=product.id,
            alert_type="demand_spike",
            severity="low",
            payload={
                "product_name": product.name,
                "spike_percentage": spike_percentage,
                "message": f"{product.name} için talep %{spike_percentage} arttı. Stok yenilenmesi önerilebilir."
            },
            is_active=True,
            acknowledged=False
        )
        db.add(alert)
        alerts_created += 1
        print(f"  📈 {product.name} - Talep %{spike_percentage} arttı")
    
    db.commit()
    print(f"\n✅ {alerts_created} talep artışı uyarısı oluşturuldu")


def main():
    db: Session = SessionLocal()
    
    try:
        # 1. Düşük stok uyarıları
        create_low_stock_alerts(db)
        
        # 2. Son kullanma tarihi uyarıları
        create_expiring_alerts(db)
        
        # 3. Talep artışı uyarıları
        create_demand_spike_alerts(db)
        
        print(f"\n{'='*60}")
        print(f"🎉 TÜM UYARILAR BAŞARIYLA OLUŞTURULDU!")
        print(f"{'='*60}")
        print(f"\n🌐 Dashboard'ı açın: http://localhost:3000")
        print(f"🚨 Uyarılar sekmesinde yeni uyarıları göreceksiniz")
        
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
