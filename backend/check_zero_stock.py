import psycopg2
conn = psycopg2.connect('host=postgres dbname=smartpharma user=postgres password=password')
cur = conn.cursor()

# Ekranda 0 görünen ürünlerin barkodları
barcodes = [
    '4716790588841',  # Minoset 500 mg
    '4085447156663',  # Aferin 500 mg
    '5559567836247',  # Apranax 275 mg
    '5081527327562',  # Apranax Forte 550 mg
    '7460501435097',  # Majezik 100 mg
    '4511900592317',  # Majezik Forte 200 mg
    '7804566024853',  # Cataflam 50 mg
    '9212993385505',  # Voltaren 50 mg
    '9016971749632'   # Arveles 25 mg
]

print('0 Stok görünen ürünlerin gerçek durumu:\n')
for barcode in barcodes:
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
        WHERE p.barcode = %s
    ''', (barcode,))
    result = cur.fetchone()
    if result:
        print(f'{result[0]}')
        print(f'  Barkod: {result[1]}')
        print(f'  Stok: {result[2]} (Eşik: {result[3]})')
        print()
    else:
        print(f'Barkod {barcode} bulunamadı!\n')

cur.close()
conn.close()
