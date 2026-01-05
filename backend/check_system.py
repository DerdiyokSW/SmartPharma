import psycopg2
import json
conn = psycopg2.connect('host=postgres dbname=smartpharma user=postgres password=password')
cur = conn.cursor()

# Aktif uyarı sayısı
cur.execute('SELECT COUNT(*) FROM alerts WHERE is_active=true')
print(f'Toplam Aktif Uyarı: {cur.fetchone()[0]}')

# Uyarı tipleri
cur.execute('SELECT alert_type, severity, COUNT(*) FROM alerts WHERE is_active=true GROUP BY alert_type, severity')
print('\nUyarı Tipleri:')
for row in cur.fetchall():
    print(f'  {row[0]} ({row[1]}): {row[2]} adet')

# Örnek uyarılar
cur.execute('SELECT a.id, p.name, a.alert_type, a.severity, a.payload, a.created_at FROM alerts a JOIN products p ON a.product_id=p.id WHERE a.is_active=true ORDER BY a.created_at DESC LIMIT 5')
print('\nSon 5 Uyarı:')
for a in cur.fetchall():
    payload = json.loads(a[4]) if a[4] else {}
    print(f'\n[{a[0]}] {a[1]}')
    print(f'  Tip: {a[2]} | Önem: {a[3]}')
    if payload:
        print(f'  Detay: {payload}')
    print(f'  Tarih: {a[5]}')

cur.close()
conn.close()
