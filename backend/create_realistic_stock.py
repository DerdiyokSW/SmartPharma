#!/usr/bin/env python3
"""
Gerçekçi stok sistemi oluştur:
1. Her ürüne yüksek başlangıç stoğu (200-400)
2. İşlenmiş reçeteleri stoklardan düş
3. Sonuçta 35-100 arası gerçekçi stoklar
"""

import psycopg2
from datetime import datetime, timedelta
import random

conn = psycopg2.connect(
    host="postgres",
    port=5432,
    database="smartpharma",
    user="postgres",
    password="password"
)

cursor = conn.cursor()

print("📦 Gerçekçi stok sistemi oluşturuluyor...\n")

# 1. Tüm eski stock_records'ı sil
cursor.execute("DELETE FROM stock_records")
print(f"🗑️  Eski kayıtlar silindi\n")

# 2. Her ürüne başlangıç stoğu ver (90 gün önce)
cursor.execute("SELECT id, name FROM products")
products = cursor.fetchall()

start_date = datetime.now() - timedelta(days=90)

for product_id, name in products:
    initial_stock = random.randint(200, 400)
    cursor.execute("""
        INSERT INTO stock_records (product_id, quantity, source, timestamp, created_at)
        VALUES (%s, %s, 'purchase', %s, %s)
    """, (product_id, initial_stock, start_date, start_date))

conn.commit()
print(f"✅ {len(products)} ürüne başlangıç stoğu verildi (200-400 arası)\n")

# 3. Reçete kalemlerini stoklardan düş
cursor.execute("""
    SELECT 
        pi.product_id,
        pi.quantity,
        p.prescription_date
    FROM prescription_items pi
    JOIN prescriptions p ON p.id = pi.prescription_id
    ORDER BY p.prescription_date
""")

prescription_items = cursor.fetchall()
print(f"📋 {len(prescription_items)} reçete kalemi işleniyor...")

processed = 0
for product_id, quantity, prescription_date in prescription_items:
    # Negatif kayıt ekle (stoktan düşme)
    cursor.execute("""
        INSERT INTO stock_records (product_id, quantity, source, timestamp, created_at)
        VALUES (%s, %s, 'prescription', %s, %s)
    """, (product_id, -quantity, prescription_date, prescription_date))
    
    processed += 1
    if processed % 500 == 0:
        print(f"   {processed}/{len(prescription_items)} işlendi...")
        conn.commit()

conn.commit()
print(f"✅ {processed} reçete kalemi stoklardan düşüldü\n")

# 4. Yeni stok durumunu kontrol et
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
        COUNT(*) as product_count,
        COUNT(*) FILTER (WHERE total_stock < 0) as negative_count
    FROM total_stocks
""")

stats = cursor.fetchone()
print(f"📊 Yeni Stok Durumu:")
print(f"   Min: {stats[0]}")
print(f"   Max: {stats[1]}")
print(f"   Ortalama: {stats[2]}")
print(f"   Negatif stok: {stats[4]} ürün")

# 5. Negatif stokları düzelt (acil alım simüle et)
if stats[4] > 0:
    print(f"\n⚠️  {stats[4]} ürünün stoğu negatif, acil alım ekleniyor...")
    
    cursor.execute("""
        WITH total_stocks AS (
            SELECT product_id, COALESCE(SUM(quantity), 0) as total_stock
            FROM stock_records
            GROUP BY product_id
        )
        SELECT product_id, total_stock
        FROM total_stocks
        WHERE total_stock < 0
    """)
    
    negative_products = cursor.fetchall()
    
    for product_id, current_stock in negative_products:
        # Negatifi dengelemek için + hedef stok (50-80 arası)
        needed = abs(current_stock) + random.randint(50, 80)
        cursor.execute("""
            INSERT INTO stock_records (product_id, quantity, source, timestamp, created_at)
            VALUES (%s, %s, 'emergency_purchase', %s, %s)
        """, (product_id, needed, datetime.now(), datetime.now()))
    
    conn.commit()
    print(f"✅ Negatif stoklar düzeltildi")

# 6. Final durumu göster
cursor.execute("""
    WITH total_stocks AS (
        SELECT product_id, COALESCE(SUM(quantity), 0) as total_stock
        FROM stock_records
        GROUP BY product_id
    )
    SELECT 
        MIN(total_stock) as min_stock,
        MAX(total_stock) as max_stock,
        AVG(total_stock)::int as avg_stock
    FROM total_stocks
""")

final_stats = cursor.fetchone()
print(f"\n📊 Final Stok Durumu:")
print(f"   Min: {final_stats[0]}")
print(f"   Max: {final_stats[1]}")
print(f"   Ortalama: {final_stats[2]}")

cursor.close()
conn.close()

print("\n✅ Gerçekçi stok sistemi hazır! Stoklar artık azalarak gösterilecek.")
