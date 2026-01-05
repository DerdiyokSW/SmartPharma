#!/usr/bin/env python3
"""
Tüm ürünlere random stok kayıtları ekle
Her ürün için kritik eşiğin üzerinde stok oluştur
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

# Stok kaydı olmayan veya az olan ürünleri al
cursor.execute("""
    SELECT 
        p.id, 
        p.name, 
        p.alert_threshold,
        COALESCE(SUM(s.quantity), 0) as current_stock
    FROM products p
    LEFT JOIN stock_records s ON p.id = s.product_id
    GROUP BY p.id, p.name, p.alert_threshold
    ORDER BY p.id
""")

products = cursor.fetchall()

print(f"📦 {len(products)} ürün için stok kayıtları ekleniyor...\n")

# Çeşitli kaynaklar
sources = ['delivery', 'transfer', 'adjustment', 'purchase', 'restock']

added_count = 0
updated_count = 0

for product_id, name, alert_threshold, current_stock in products:
    # Her ürün için 2-5 arası random stok kaydı ekle
    num_records = random.randint(2, 5)
    
    # Son 30 gün içinde farklı tarihlerde kayıtlar
    for i in range(num_records):
        days_ago = random.randint(0, 30)
        hours_ago = random.randint(0, 23)
        timestamp = datetime.now() - timedelta(days=days_ago, hours=hours_ago)
        
        # Her kayıt için kritik eşiğin %50-150'si arası stok ekle
        quantity = random.randint(
            int(alert_threshold * 0.5),
            int(alert_threshold * 1.5)
        )
        
        source = random.choice(sources)
        
        cursor.execute("""
            INSERT INTO stock_records (product_id, quantity, source, timestamp, created_at)
            VALUES (%s, %s, %s, %s, %s)
        """, (product_id, quantity, source, timestamp, datetime.now()))
        
        added_count += 1
    
    updated_count += 1
    
    if updated_count % 100 == 0:
        print(f"✅ {updated_count}/{len(products)} ürün işlendi...")
        conn.commit()

conn.commit()

print(f"\n✅ {added_count} stok kaydı eklendi!")
print(f"✅ {updated_count} ürün güncellendi!")

# Toplam stok kayıtlarını göster
cursor.execute("SELECT COUNT(*) FROM stock_records")
total_records = cursor.fetchone()[0]
print(f"\n📊 Toplam stok kaydı: {total_records}")

# Ürün başına ortalama kayıt
cursor.execute("""
    SELECT AVG(record_count) 
    FROM (
        SELECT COUNT(*) as record_count 
        FROM stock_records 
        GROUP BY product_id
    ) as counts
""")
avg_records = cursor.fetchone()[0]
print(f"📊 Ürün başına ortalama kayıt: {avg_records:.1f}")

cursor.close()
conn.close()

print("\n✅ İşlem tamamlandı!")
