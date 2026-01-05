"""
DATABASE RESET VE STOK AYARLAMA
================================
Bu script:
1. Tüm hastaları, reçeteleri, reçete kalemlerini, uyarıları siler
2. Ürünleri korur (201 adet)
3. Stokları kritik eşiğin %10-50'si arasında ayarlar (0-20 arası düşük)
4. Batch ekleme için hazırlık yapar
"""

import sys
import os

# Backend app modülünü import edebilmek için path ekle
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
import random

# Database bağlantısı (Docker container)
DATABASE_URL = "postgresql://postgres:password@localhost:5432/smartpharma"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

def reset_database():
    """Hastaları, reçeteleri, alertleri sil - Ürünleri koru"""
    db = SessionLocal()
    try:
        print("🗑️  Veritabanı temizleniyor...")
        
        # 1. Reçete kalemlerini sil (foreign key olduğu için önce bunlar)
        result = db.execute(text("DELETE FROM prescription_items"))
        print(f"   ✅ {result.rowcount} reçete kalemi silindi")
        
        # 2. Reçeteleri sil
        result = db.execute(text("DELETE FROM prescriptions"))
        print(f"   ✅ {result.rowcount} reçete silindi")
        
        # 3. Hastaları sil
        result = db.execute(text("DELETE FROM patients"))
        print(f"   ✅ {result.rowcount} hasta silindi")
        
        # 4. Uyarıları sil
        result = db.execute(text("DELETE FROM alerts"))
        print(f"   ✅ {result.rowcount} uyarı silindi")
        
        # 5. Stok kayıtlarını sil
        result = db.execute(text("DELETE FROM stock_records"))
        print(f"   ✅ {result.rowcount} stok kaydı silindi")
        
        db.commit()
        print("✅ Temizleme tamamlandı!\n")
        
    except Exception as e:
        print(f"❌ Hata: {e}")
        db.rollback()
    finally:
        db.close()


def reset_stock_levels():
    """Stokları kritik eşiğin %10-50'si arasında ayarla"""
    db = SessionLocal()
    try:
        print("📦 Stok seviyeleri ayarlanıyor...")
        
        # Tüm ürünleri getir
        products = db.execute(text("""
            SELECT id, name, alert_threshold 
            FROM products 
            ORDER BY id
        """)).fetchall()
        
        print(f"   📊 {len(products)} ürün bulundu\n")
        
        for product in products:
            product_id = product[0]
            name = product[1]
            alert_threshold = product[2]
            
            # Kritik eşiğin %5-30 üstü (yakın ama üstte)
            # Örnek: alert_threshold=50 → stok 52-65 arası
            # Böylece birkaç reçete işlenince hemen kritik seviyeye düşer
            min_stock = int(alert_threshold * 1.05)
            max_stock = int(alert_threshold * 1.30)
            new_quantity = random.randint(min_stock, max_stock)
            
            # Yeni stok kaydı oluştur
            db.execute(text("""
                INSERT INTO stock_records (product_id, quantity, source, timestamp)
                VALUES (:product_id, :quantity, 'initial_reset', NOW())
            """), {
                'product_id': product_id,
                'quantity': new_quantity
            })
            
            # İlaç adını kısalt (çok uzunsa)
            short_name = name[:30] + '...' if len(name) > 30 else name
            
            print(f"   📦 {short_name:<35} Eşik: {alert_threshold:>3} → Stok: {new_quantity:>3}")
        
        db.commit()
        print(f"\n✅ {len(products)} ürünün stoğu ayarlandı!")
        print("   💡 Stoklar kritik seviyede - Reçete eklenince uyarı verecek!\n")
        
    except Exception as e:
        print(f"❌ Hata: {e}")
        db.rollback()
    finally:
        db.close()


def initialize_batch_tracker():
    """Batch takip dosyasını oluştur"""
    tracker_file = os.path.join(os.path.dirname(__file__), 'last_batch_date.json')
    
    import json
    from datetime import datetime
    
    # Başlangıç tarihi: Bugün (1 Ocak 2026)
    initial_data = {
        "last_date": "2026-01-01",
        "last_time": "09:00:00",
        "batches_added": 0,
        "total_patients": 0
    }
    
    with open(tracker_file, 'w', encoding='utf-8') as f:
        json.dump(initial_data, f, indent=2, ensure_ascii=False)
    
    print("📅 Batch takip dosyası oluşturuldu: last_batch_date.json")
    print(f"   Başlangıç tarihi: {initial_data['last_date']}")
    print(f"   Başlangıç saati: {initial_data['last_time']}\n")


if __name__ == "__main__":
    print("=" * 60)
    print("SMARTPHARMA - DATABASE RESET VE BATCH HAZIRLIK")
    print("=" * 60)
    print()
    
    # Otomatik devam (onay gerekmiyor)
    print("⚠️  Tüm hastalar, reçeteler ve uyarılar silinecek!")
    print("✅ Otomatik olarak devam ediliyor...")
    print()
    
    # 1. Database'i temizle
    reset_database()
    
    # 2. Stokları ayarla
    reset_stock_levels()
    
    # 3. Batch tracker başlat
    initialize_batch_tracker()
    
    print("=" * 60)
    print("✅ HAZIRLIK TAMAMLANDI!")
    print("=" * 60)
    print()
    print("📝 Sıradaki adım:")
    print("   python batch_add.py --count 15")
    print("   (0-25 arası random hasta ekleyecek)")
    print()
