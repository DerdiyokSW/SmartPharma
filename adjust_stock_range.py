#!/usr/bin/env python3
"""
Tüm ürünlerin stoğunu 35-100 arasına ayarla
"""

import psycopg2
from datetime import datetime
import random

# PostgreSQL bağlantısı
conn = psycopg2.connect(
    host="localhost",
    port=5432,
    database="smartpharma",
    user="postgres",
    password="postgres123"
)

cursor = conn.cursor()

# Tüm ürünlerin mevcut stoklarını al
cursor.execute("""
    SELECT 
        p.id, 
        p.name,
        COALESCE(SUM(s.quantity), 0) as current_stock
    FROM products p
    LEFT JOIN stock_records s ON p.id = s.product_id
    GROUP BY p.id, p.name
    ORDER BY p.id
""")

products = cursor.fetchall()

print(f"📦 {len(products)} ürünün stoğu 35-100 arasına ayarlanıyor...\n")

adjusted_count = 0

for product_id, name, current_stock in products:
    # Hedef stok: 35-100 arası random
    target_stock = random.randint(35, 100)
    
    # Gerekli ayarlama
    adjustment = target_stock - int(current_stock)
    
    if adjustment != 0:
        # Ayarlama kaydı ekle
        cursor.execute("""
            INSERT INTO stock_records (product_id, quantity, source, timestamp, created_at)
            VALUES (%s, %s, 'adjustment', %s, %s)
        """, (product_id, adjustment, datetime.now(), datetime.now()))
        
        adjusted_count += 1
        
        if adjusted_count % 50 == 0:
            print(f"✅ {adjusted_count}/{len(products)} ürün ayarlandı...")
            conn.commit()

conn.commit()

print(f"\n✅ {adjusted_count} ürün ayarlandı!")

# Yeni stok istatistiklerini göster
cursor.execute("""
    SELECT 
        MIN(total_stock) as min_stock,
        MAX(total_stock) as max_stock,
        AVG(total_stock)::int as avg_stock
    FROM (
        SELECT COALESCE(SUM(quantity), 0) as total_stock
        FROM stock_records
        GROUP BY product_id
    ) as stocks
""")

stats = cursor.fetchone()
print(f"\n📊 Yeni Stok Aralığı:")
print(f"   Min: {stats[0]}")
print(f"   Max: {stats[1]}")
print(f"   Ortalama: {stats[2]}")

cursor.close()
conn.close()

print("\n✅ İşlem tamamlandı!")
