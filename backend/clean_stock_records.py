#!/usr/bin/env python3
"""
Stok kayıtlarını temizle ve 35-100 aralığına getir
Tüm eski kayıtları sil, her ürün için tek bir temiz kayıt oluştur
"""

import psycopg2
from datetime import datetime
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

print("📦 Stok kayıtları temizleniyor ve yeniden düzenleniyor...\n")

# 1. Tüm ürünlerin ID'lerini al
cursor.execute("SELECT id, name FROM products ORDER BY id")
products = cursor.fetchall()

print(f"✅ {len(products)} ürün bulundu")

# 2. Tüm eski stock_records kayıtlarını sil
cursor.execute("DELETE FROM stock_records")
deleted_count = cursor.rowcount
print(f"🗑️  {deleted_count} eski kayıt silindi")

# 3. Her ürün için 35-100 arası tek bir temiz kayıt oluştur
for product_id, name in products:
    stock = random.randint(35, 100)
    cursor.execute("""
        INSERT INTO stock_records (product_id, quantity, source, timestamp, created_at)
        VALUES (%s, %s, 'initial_stock', %s, %s)
    """, (product_id, stock, datetime.now(), datetime.now()))

conn.commit()

print(f"✅ {len(products)} ürün için yeni stok kayıtları oluşturuldu\n")

# 4. Yeni stok istatistiklerini göster
cursor.execute("""
    WITH total_stocks AS (
        SELECT product_id, COALESCE(SUM(quantity), 0) as total_stock
        FROM stock_records
        GROUP BY product_id
    )
    SELECT 
        MIN(total_stock) as min_stock,
        MAX(total_stock) as max_stock,
        AVG(total_stock)::int as avg_stock,
        COUNT(*) as product_count
    FROM total_stocks
""")

stats = cursor.fetchone()
print(f"📊 Yeni Stok Durumu:")
print(f"   Min: {stats[0]}")
print(f"   Max: {stats[1]}")
print(f"   Ortalama: {stats[2]}")
print(f"   Ürün sayısı: {stats[3]}")

cursor.close()
conn.close()

print("\n✅ Temizlik tamamlandı! Grafikler artık düzgün görünecek.")
