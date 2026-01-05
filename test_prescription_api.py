import requests
import json

try:
    response = requests.get('http://localhost:8000/api/prescriptions?limit=5')
    print(f'Status: {response.status_code}')
    if response.status_code == 200:
        data = response.json()
        print(f'Reçete sayısı: {len(data)}')
        for i, p in enumerate(data[:3], 1):
            print(f'\n{i}. Reçete:')
            print(f'   ID: {p.get("id")}')
            print(f'   No: {p.get("prescription_no")}')
            print(f'   Patient ID: {p.get("patient_id")}')
            print(f'   Doktor: {p.get("doctor_name")}')
            print(f'   Tarih: {p.get("prescription_date")}')
    else:
        print(f'Hata: {response.text}')
except Exception as e:
    print(f'Connection error: {e}')
