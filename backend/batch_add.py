"""
BATCH HASTA EKLEME - CSV'DEN REAL-TIME
========================================
Bu script:
1. CSV'den random 0-25 hasta seçer
2. Her hasta için reçetelerini ve ilaçlarını ekler
3. Stokları günceller ve kritik eşiğe düşerse uyarı oluşturur
4. Tarihleri otomatik artırır (prescription_date ve created_at)
5. last_batch_date.json'da son durumu saklar

Kullanım:
    python batch_add.py --count 15    # 15 hasta ekle
    python batch_add.py               # 0-25 arası random
"""

import sys
import os
import json
import random
import argparse
from datetime import datetime, timedelta
import pandas as pd

# Backend app modülünü import edebilmek için path ekle
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.db.models import Patient, Prescription, PrescriptionItem, StockRecord, Alert, Product

# Database bağlantısı (Docker container)
DATABASE_URL = "postgresql://postgres:password@postgres:5432/smartpharma"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

# CSV dosyaları
CSV_DIR = os.path.dirname(__file__)
TRACKER_FILE = os.path.join(CSV_DIR, 'last_batch_date.json')


def load_batch_tracker():
    """Son batch bilgilerini yükle"""
    if not os.path.exists(TRACKER_FILE):
        # İlk çalıştırma
        return {
            "last_date": "2026-01-01",
            "last_time": "09:00:00",
            "batches_added": 0,
            "total_patients": 0
        }
    
    with open(TRACKER_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_batch_tracker(data):
    """Batch bilgilerini kaydet"""
    with open(TRACKER_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def get_next_datetime(tracker):
    """Bir sonraki batch için tarih/saat hesapla"""
    last_date = datetime.strptime(tracker['last_date'], '%Y-%m-%d')
    last_time = datetime.strptime(tracker['last_time'], '%H:%M:%S').time()
    
    # Son tarih + saat
    last_datetime = datetime.combine(last_date, last_time)
    
    # 2-6 saat ekle (aynı gün içinde birkaç batch olabilir)
    hours_to_add = random.randint(2, 6)
    next_datetime = last_datetime + timedelta(hours=hours_to_add)
    
    # Eğer 20:00'ı geçtiyse ertesi güne at (09:00'dan başla)
    if next_datetime.hour >= 20:
        next_datetime = next_datetime.replace(hour=9, minute=0, second=0) + timedelta(days=1)
    
    return next_datetime


def load_csv_data():
    """CSV dosyalarını yükle"""
    print("📂 CSV dosyaları yükleniyor...")
    
    hastalar = pd.read_csv(os.path.join(CSV_DIR, 'hastalar.csv'))
    receteler = pd.read_csv(os.path.join(CSV_DIR, 'receteler.csv'))
    recete_kalemleri = pd.read_csv(os.path.join(CSV_DIR, 'recete_kalemleri.csv'))
    
    print(f"   ✅ {len(hastalar)} hasta")
    print(f"   ✅ {len(receteler)} reçete")
    print(f"   ✅ {len(recete_kalemleri)} reçete kalemi\n")
    
    return hastalar, receteler, recete_kalemleri


def get_or_create_patient(db, patient_dict, batch_datetime):
    """Hasta varsa getir, yoksa oluştur"""
    tc_no = str(patient_dict['tc_no'])
    
    # TC ile kontrol et
    patient = db.query(Patient).filter(Patient.tc_no == tc_no).first()
    
    if patient:
        return patient, False  # Zaten var
    
    # Yeni hasta oluştur
    patient = Patient(
        tc_no=tc_no,
        first_name=str(patient_dict['first_name']),
        last_name=str(patient_dict['last_name']),
        birth_date=pd.to_datetime(patient_dict['birth_date']).date(),
        phone=str(patient_dict['phone']) if pd.notna(patient_dict['phone']) else None,
        email=str(patient_dict['email']) if pd.notna(patient_dict['email']) else None,
        blood_type=str(patient_dict['blood_type']) if pd.notna(patient_dict['blood_type']) else None,
        chronic_diseases=str(patient_dict['chronic_diseases']) if pd.notna(patient_dict['chronic_diseases']) else None,
        allergies=str(patient_dict['allergies']) if pd.notna(patient_dict['allergies']) else None,
        created_at=batch_datetime
    )
    db.add(patient)
    db.flush()
    
    return patient, True  # Yeni eklendi


def process_prescription(db, prescription_row, items_df, batch_datetime):
    """Reçete ve kalemlerini işle, stokları güncelle"""
    prescription_no = str(prescription_row['prescription_no'])
    
    # Reçete oluştur
    prescription = Prescription(
        prescription_no=prescription_no,
        patient_id=prescription_row['patient_id'],
        doctor_name=str(prescription_row['doctor_name']),
        diagnosis=str(prescription_row['diagnosis']) if pd.notna(prescription_row['diagnosis']) else None,
        notes=str(prescription_row['notes']) if 'notes' in prescription_row and pd.notna(prescription_row['notes']) else None,
        prescription_date=batch_datetime.date(),  # Batch tarihi
        created_at=batch_datetime
    )
    db.add(prescription)
    db.flush()
    
    # Reçete kalemlerini işle
    prescription_items = items_df[items_df['prescription_no'] == prescription_no]
    
    alerts_created = []
    
    for _, item_row in prescription_items.iterrows():
        barcode = str(item_row['product_barcode'])
        quantity = int(item_row['quantity'])
        
        # Ürünü bul
        product = db.query(Product).filter(Product.barcode == barcode).first()
        if not product:
            continue
        
        # Reçete kalemi oluştur
        item = PrescriptionItem(
            prescription_id=prescription.id,
            product_id=product.id,
            quantity=quantity,
            dosage=str(item_row['dosage']) if pd.notna(item_row['dosage']) else None,
            duration_days=int(item_row['duration_days']) if pd.notna(item_row['duration_days']) else None,
            usage_instructions=str(item_row['usage_instructions']) if pd.notna(item_row['usage_instructions']) else None
        )
        db.add(item)
        
        # 💥 KRİTİK: Stok güncelle (NEGATİF kayıt ekle)
        # Sistemimiz kümülatif: Her kayıt +/- harekettir, snapshot değil!
        # Reçete = stok azalır = NEGATİF quantity
        stock_record = StockRecord(
            product_id=product.id,
            quantity=-quantity,  # ❗ NEGATİF - Stoktan düş
            source='prescription',
            timestamp=batch_datetime,
            created_at=batch_datetime
        )
        db.add(stock_record)
        
        # Kritik eşik kontrolü için mevcut toplam stoğu hesapla
        from sqlalchemy import func
        total_stock = db.query(func.sum(StockRecord.quantity)).filter(
            StockRecord.product_id == product.id
        ).scalar() or 0
        
        # Kritik eşik kontrolü - UYARI OLUŞTUR
        if total_stock <= product.alert_threshold:
            severity = 'high' if total_stock < product.alert_threshold * 0.5 else 'medium'
            
            alert = Alert(
                product_id=product.id,
                alert_type='low_stock',
                severity=severity,
                payload={
                    'product_name': product.name,
                    'current_stock': total_stock,
                    'alert_threshold': product.alert_threshold,
                    'message': f"{product.name} stoğu kritik seviyede! Mevcut: {total_stock}, Eşik: {product.alert_threshold}"
                },
                is_active=True,
                acknowledged=False,
                created_at=batch_datetime
            )
            db.add(alert)
            alerts_created.append(product.name)
    
    return len(prescription_items), alerts_created


def add_batch(count=None):
    """Belirtilen sayıda hasta ekle (None ise 0-25 arası random)"""
    db = SessionLocal()
    
    try:
        # Tracker yükle
        tracker = load_batch_tracker()
        
        # CSV'leri yükle
        hastalar_df, receteler_df, recete_kalemleri_df = load_csv_data()
        
        # Hasta sayısı belirle
        if count is None:
            count = random.randint(5, 25)
        
        print(f"🎲 {count} hasta eklenecek\n")
        
        # Batch tarih/saati hesapla
        batch_datetime = get_next_datetime(tracker)
        print(f"📅 Batch Tarihi: {batch_datetime.strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        # Random hastalar seç
        # Sadece reçetesi olan hastaları seç
        existing_tcs = set([p[0] for p in db.query(Patient.tc_no).all()])
        
        # Reçetesi olan hastalar
        patients_with_prescriptions = receteler_df['patient_tc_no'].unique()
        hastalar_with_rx = hastalar_df[hastalar_df['tc_no'].isin(patients_with_prescriptions)]
        
        # Daha önce eklenmemiş hastaları filtrele
        available_patients = hastalar_with_rx[~hastalar_with_rx['tc_no'].astype(str).isin(existing_tcs)]
        
        if len(available_patients) < count:
            print(f"⚠️  Yeterli yeni hasta yok! Mevcut: {len(available_patients)}")
            count = len(available_patients)
        
        selected_patients = available_patients.sample(n=count)
        
        print("=" * 70)
        print("BATCH İŞLEME BAŞLADI")
        print("=" * 70)
        
        total_prescriptions = 0
        total_items = 0
        total_alerts = 0
        new_patients = 0
        
        for idx, (_, patient_row) in enumerate(selected_patients.iterrows(), 1):
            tc_no = str(patient_row['tc_no'])
            tc_no_int = int(patient_row['tc_no'])
            
            # Hastayı ekle
            patient, is_new = get_or_create_patient(db, patient_row, batch_datetime)
            if is_new:
                new_patients += 1
            
            # Hastanın reçetelerini bul (int ile karşılaştır)
            patient_prescriptions = receteler_df[receteler_df['patient_tc_no'] == tc_no_int]
            
            print(f"\n[{idx}/{count}] 👤 {patient.first_name} {patient.last_name} (TC: {tc_no})")
            print(f"      📋 {len(patient_prescriptions)} reçete bulundu")
            
            for _, prescription_row in patient_prescriptions.iterrows():
                prescription_row_dict = prescription_row.to_dict()
                prescription_row_dict['patient_id'] = patient.id
                
                items_count, alerts = process_prescription(
                    db, 
                    prescription_row_dict, 
                    recete_kalemleri_df,
                    batch_datetime
                )
                
                total_prescriptions += 1
                total_items += items_count
                total_alerts += len(alerts)
                
                if alerts:
                    print(f"      ⚠️  {len(alerts)} uyarı oluşturuldu:")
                    for alert_product in alerts[:3]:  # İlk 3'ünü göster
                        print(f"         - {alert_product}")
        
        # Commit
        db.commit()
        
        # Tracker güncelle
        tracker['last_date'] = batch_datetime.strftime('%Y-%m-%d')
        tracker['last_time'] = batch_datetime.strftime('%H:%M:%S')
        tracker['batches_added'] += 1
        tracker['total_patients'] += new_patients
        save_batch_tracker(tracker)
        
        # Özet
        print("\n" + "=" * 70)
        print("✅ BATCH TAMAMLANDI!")
        print("=" * 70)
        print(f"📊 İstatistikler:")
        print(f"   👤 Yeni Hasta: {new_patients}")
        print(f"   📋 Reçete: {total_prescriptions}")
        print(f"   💊 İlaç Kalemi: {total_items}")
        print(f"   ⚠️  Uyarı Oluştu: {total_alerts}")
        print(f"   📅 Sonraki Batch: ~{get_next_datetime(tracker).strftime('%Y-%m-%d %H:%M')}")
        print("=" * 70)
        print()
        
    except Exception as e:
        print(f"\n❌ HATA: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Batch hasta ekleme')
    parser.add_argument('--count', type=int, help='Eklenecek hasta sayısı (varsayılan: 0-25 arası random)')
    
    args = parser.parse_args()
    
    print("\n" + "=" * 70)
    print("SMARTPHARMA - BATCH HASTA EKLEME")
    print("=" * 70)
    print()
    
    add_batch(args.count)

