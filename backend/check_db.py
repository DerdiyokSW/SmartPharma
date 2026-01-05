import psycopg2
conn = psycopg2.connect('host=postgres dbname=smartpharma user=postgres password=password')
cur = conn.cursor()

# Stok 0 olan ürünler
cur.execute('''
    SELECT p.name, p.barcode, sr.quantity, p.alert_threshold
    FROM products p
    LEFT JOIN LATERAL (
        SELECT quantity 
        FROM stock_records 
        WHERE product_id = p.id 
        ORDER BY timestamp DESC 
        LIMIT 1
    ) sr ON true
    WHERE sr.quantity = 0 OR sr.quantity IS NULL
    LIMIT 20
''')
print('Stok 0 veya NULL olan ürünler:')
products = cur.fetchall()
if products:
    for p in products:
        print(f'  {p[0]} (Barkod: {p[1]}): Stok={p[2]}, Eşik={p[3]}')
else:
    print('  Hiç yok!')

# Reçete durumu
print('\nReçete Durumu:')
cur.execute('SELECT COUNT(*) FROM prescriptions')
print(f'Toplam Reçete: {cur.fetchone()[0]}')

cur.execute('SELECT COUNT(*) FROM prescription_items')
print(f'Toplam Reçete Kalemi: {cur.fetchone()[0]}')

cur.execute('''
    SELECT p.prescription_no, pat.first_name, pat.last_name, p.prescription_date, 
           (SELECT COUNT(*) FROM prescription_items WHERE prescription_id = p.id) as item_count
    FROM prescriptions p
    JOIN patients pat ON p.patient_id = pat.id
    ORDER BY p.created_at DESC
    LIMIT 5
''')
print('\nSon 5 Reçete:')
for rec in cur.fetchall():
    print(f'  {rec[0]} - {rec[1]} {rec[2]} ({rec[3]}) - {rec[4]} kalem')

cur.close()
conn.close()
