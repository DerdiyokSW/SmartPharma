#!/usr/bin/env python3
"""
Son 7 gün içinde daha fazla stok hareketi ekle
Ürünlerin stoklarını daha aktif göster
"""

import psycopg2
from datetime import datetime, timedelta
import random

# PostgreSQL bağlantısı
conn = psycopg2.connect(
    host="postgres",
    port=5432,
    database="smartpharma",
    user="postgres",
    password="password"
)

cursor = conn.cursor()

# Tüm ürünleri al
cursor.execute("""
    SELECT id, name, alert_threshold
    FROM products
    ORDER BY id
""")

products = cursor.fetchall()

print(f"📦 {len(products)} ürün için son 7 günde stok hareketleri ekleniyor...\n")

# Kaynaklar
sources = ['delivery', 'purchase', 'restock', 'adjustment', 'transfer']

added_count = 0

for product_id, name, alert_threshold in products:
    # Her ürün için son 7 günde 3-8 arası random stok hareketi
    num_records = random.randint(3, 8)
    
    for i in range(num_records):
        # Son 7 gün içinde random tarih
        hours_ago = random.randint(0, 7 * 24)
        timestamp = datetime.now() - timedelta(hours=hours_ago)
        
        # Kritik eşiğin %30-200'ü arası stok
        quantity = random.randint(
            int(alert_threshold * 0.3),
            int(alert_threshold * 2.0)
        )
        
        source = random.choice(sources)
        
        cursor.execute("""
            INSERT INTO stock_records (product_id, quantity, source, timestamp, created_at)
            VALUES (%s, %s, %s, %s, %s)
        """, (product_id, quantity, source, timestamp, datetime.now()))
        
        added_count += 1
    
    if (product_id % 50) == 0:
        print(f"✅ {product_id}/{len(products)} ürün işlendi...")
        conn.commit()

conn.commit()

print(f"\n✅ {added_count} yeni stok hareketi eklendi!")

# Toplam stok kayıtlarını göster
cursor.execute("SELECT COUNT(*) FROM stock_records")
total_records = cursor.fetchone()[0]
print(f"📊 Toplam stok kaydı: {total_records}")

# Son 24 saatteki hareketler
cursor.execute("""
    SELECT COUNT(*) 
    FROM stock_records 
    WHERE timestamp > NOW() - INTERVAL '24 hours'
""")
recent_records = cursor.fetchone()[0]
print(f"📊 Son 24 saatteki hareketler: {recent_records}")

cursor.close()
conn.close()

print("\n✅ İşlem tamamlandı!")
