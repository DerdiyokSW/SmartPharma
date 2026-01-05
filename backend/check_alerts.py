import psycopg2
conn = psycopg2.connect('host=postgres dbname=smartpharma user=postgres password=password')
cur = conn.cursor()
cur.execute('SELECT a.id, p.name, a.message, a.created_at FROM alerts a JOIN products p ON a.product_id=p.id WHERE a.is_active=true ORDER BY a.created_at DESC LIMIT 10')
print('Son 10 aktif uyarı:')
alerts = cur.fetchall()
if alerts:
    for a in alerts:
        print(f'\n[{a[0]}] {a[1]}')
        print(f'  Mesaj: {a[2]}')
        print(f'  Tarih: {a[3]}')
else:
    print('Uyarı bulunamadı')
cur.close()
conn.close()
