#!/usr/bin/env python3
"""
Tüm 0 veya kritik eşiğin altında olan ürünlerin stoklarını
kritik eşikten %30 fazla olacak şekilde güncelle
"""

import psycopg2
from datetime import datetime

# PostgreSQL bağlantısı
conn = psycopg2.connect(
    host="postgres",
    port=5432,
    database="smartpharma",
    user="postgres",
    password="password"
)

cursor = conn.cursor()

# 0 stoklu veya kritik eşiğin altında olan ürünleri bul
query = """
    SELECT 
        p.id, 
        p.name, 
        COALESCE(SUM(s.quantity), 0) as current_stock, 
        p.alert_threshold
    FROM products p
    LEFT JOIN stock_records s ON p.id = s.product_id
    GROUP BY p.id, p.name, p.alert_threshold
    HAVING COALESCE(SUM(s.quantity), 0) < p.alert_threshold
    ORDER BY current_stock
"""

cursor.execute(query)
products_to_fix = cursor.fetchall()

if not products_to_fix:
    print("✅ Tüm ürünlerin stoğu yeterli seviyede!")
    conn.close()
    exit(0)

print(f"🔧 {len(products_to_fix)} ürünün stoğu güncellenecek...\n")

for product_id, name, current_stock, alert_threshold in products_to_fix:
    # Hedef stok: kritik eşikten %30 fazla
    target_stock = int(alert_threshold * 1.3)
    needed_stock = target_stock - int(current_stock)
    
    if needed_stock > 0:
        # Stok kaydı ekle
        cursor.execute("""
            INSERT INTO stock_records (product_id, quantity, change_type, timestamp)
            VALUES (%s, %s, 'adjustment', %s)
        """, (product_id, needed_stock, datetime.now()))
        
        print(f"✅ {name}: {int(current_stock)} → {target_stock} (+{needed_stock})")

conn.commit()
print(f"\n✅ {len(products_to_fix)} ürünün stoğu güncellendi!")

# Uyarıları otomatik kapat
cursor.execute("""
    UPDATE alerts 
    SET status = 'resolved', 
        resolved_at = NOW()
    WHERE alert_type = 'low_stock' 
    AND status != 'resolved'
""")

resolved_count = cursor.rowcount
if resolved_count > 0:
    print(f"✅ {resolved_count} stok uyarısı otomatik kapatıldı!")

conn.commit()
cursor.close()
conn.close()

print("\n✅ İşlem tamamlandı!")
