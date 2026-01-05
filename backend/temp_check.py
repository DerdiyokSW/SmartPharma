import pandas as pd
import psycopg2

conn = psycopg2.connect('host=postgres dbname=smartpharma user=postgres password=password')
cur = conn.cursor()
cur.execute('SELECT tc_no, first_name, last_name FROM patients LIMIT 5')
patients = cur.fetchall()
print('Son eklenen hastalar:')
for p in patients:
    print(f'  TC: {p[0]} - {p[1]} {p[2]}')
cur.close()
conn.close()

receteler = pd.read_csv('/app/receteler.csv')
tc_samples = [p[0] for p in patients]
for tc in tc_samples:
    recs = receteler[receteler['patient_tc_no'] == int(tc)]
    print(f'TC {tc}: {len(recs)} reçete')
