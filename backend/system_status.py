import psycopg2
conn = psycopg2.connect('host=postgres dbname=smartpharma user=postgres password=password')
cur = conn.cursor()

print(' SİSTEM DURUMU')
print('=' * 50)

# Genel istatistikler
cur.execute('SELECT COUNT(*) FROM patients')
print(f'Toplam Hasta: {cur.fetchone()[0]}')

cur.execute('SELECT COUNT(*) FROM prescriptions')
print(f'Toplam Reçete: {cur.fetchone()[0]}')

cur.execute('SELECT COUNT(*) FROM prescription_items')
print(f'Toplam İlaç Kalemi: {cur.fetchone()[0]}')

cur.execute('SELECT COUNT(*) FROM alerts WHERE is_active=true')
print(f'Aktif Uyarı: {cur.fetchone()[0]}')

# Günlük reçete dağılımı
print('\n GÜNLÜK REÇETE DAĞILIMI')
print('=' * 50)
cur.execute('SELECT DATE(prescription_date), COUNT(*) FROM prescriptions GROUP BY DATE(prescription_date) ORDER BY DATE(prescription_date)')
for date, count in cur.fetchall():
    print(f'{date}: {count} reçete')

# Kritik stok sayısı
print('\n  KRİTİK STOK UYARILARI')
print('=' * 50)
cur.execute('SELECT alert_type, severity, COUNT(*) FROM alerts WHERE is_active=true GROUP BY alert_type, severity ORDER BY severity DESC')
for alert_type, severity, count in cur.fetchall():
    icon = '' if severity == 'high' else '' if severity == 'medium' else ''
    print(f'{icon} {alert_type} ({severity}): {count} adet')

# Stok durumu
print('\n STOK DURUMU')
print('=' * 50)
cur.execute('''
    SELECT 
        COUNT(DISTINCT p.id) as total_products,
        COUNT(DISTINCT CASE WHEN sr.quantity <= p.alert_threshold THEN p.id END) as critical_products,
        COUNT(DISTINCT CASE WHEN sr.quantity > p.alert_threshold THEN p.id END) as normal_products
    FROM products p
    LEFT JOIN LATERAL (
        SELECT quantity 
        FROM stock_records 
        WHERE product_id = p.id 
        ORDER BY timestamp DESC 
        LIMIT 1
    ) sr ON true
''')
total, critical, normal = cur.fetchone()
print(f'Toplam Ürün: {total}')
print(f'Kritik Stok: {critical} ürün')
print(f'Normal Stok: {normal} ürün')

cur.close()
conn.close()
