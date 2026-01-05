#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gerçek zamanlı eczane simülasyonu V2:
- Hastaları ve reçetelerini rastgele sırayla ekle
- Her reçete için stokları düşür
- Her 50 hastada bir AI analizi yap
"""

import sys
from pathlib import Path
import pandas as pd

# Proje kök dizinini sys.path'e ekle
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy.orm import Session
from sqlalchemy import func
from app.db.database import SessionLocal
from app.db.models import Patient, Prescription, PrescriptionItem, Product, StockRecord, Alert
from datetime import datetime
import random


def load_data_from_csv():
    """CSV dosyalarından veriyi yükle"""
    data_dir = Path(__file__).parent
    
    patients_df = pd.read_csv(data_dir / "hastalar.csv")
    prescriptions_df = pd.read_csv(data_dir / "receteler.csv")
    items_df = pd.read_csv(data_dir / "recete_kalemleri.csv")
    
    return patients_df, prescriptions_df, items_df


def get_or_create_patient(db: Session, patient_data_dict):
    """Hastayı DB'ye ekle veya varsa getir"""
    tc_no = str(patient_data_dict['tc_no'])
    
    # Varsa getir
    existing_patient = db.query(Patient).filter(Patient.tc_no == tc_no).first()
    if existing_patient:
        return existing_patient, False  # False = yeni değil
    
    # Yoksa oluştur
    chronic_diseases = patient_data_dict.get('chronic_diseases')
    if pd.notna(chronic_diseases) and chronic_diseases:
        if isinstance(chronic_diseases, str):
            chronic_diseases = [d.strip() for d in chronic_diseases.split(',')]
    else:
        chronic_diseases = None
    
    allergies = patient_data_dict.get('allergies')
    if pd.notna(allergies) and allergies:
        if isinstance(allergies, str):
            allergies = [a.strip() for a in allergies.split(',')]
    else:
        allergies = None
    
    patient = Patient(
        tc_no=tc_no,
        first_name=str(patient_data_dict.get('first_name', '')),
        last_name=str(patient_data_dict.get('last_name', '')),
        birth_date=str(patient_data_dict.get('birth_date', '')),
        phone=str(patient_data_dict.get('phone', '')) if pd.notna(patient_data_dict.get('phone')) else None,
        email=str(patient_data_dict.get('email', '')) if pd.notna(patient_data_dict.get('email')) and patient_data_dict.get('email') != 'nan' else None,
        blood_type=str(patient_data_dict.get('blood_type', '')) if pd.notna(patient_data_dict.get('blood_type')) else None,
        chronic_diseases=chronic_diseases,
        allergies=allergies
    )
    db.add(patient)
    db.flush()
    
    return patient, True  # True = yeni hasta


def process_prescription(db: Session, prescription_dict, patient, items_df, products_cache):
    """Reçeteyi işle ve stokları güncelle"""
    # Reçete kaydını oluştur
    prescription = Prescription(
        patient_id=patient.id,
        prescription_no=prescription_dict['prescription_no'],
        doctor_name=prescription_dict['doctor_name'],
        diagnosis=prescription_dict.get('diagnosis', 'Genel Tedavi'),
        prescription_date=prescription_dict['prescription_date'],
        hospital=prescription_dict.get('hospital'),
        notes=prescription_dict.get('notes')
    )
    db.add(prescription)
    db.flush()
    
    # Bu reçetenin kalemlerini bul
    prescription_items = items_df[items_df['prescription_no'] == prescription_dict['prescription_no']]
    
    # Her kalemi işle
    for _, item_row in prescription_items.iterrows():
        product_barcode = str(item_row['product_barcode'])
        quantity = int(item_row['quantity'])
        
        # Barkoddan product_id'yi bul
        product = db.query(Product).filter(Product.barcode == product_barcode).first()
        if not product:
            print(f"⚠️  Barkod bulunamadı: {product_barcode} - atlaniyor")
            continue
        
        product_id = product.id
        
        # Reçete kalemi ekle
        item = PrescriptionItem(
            prescription_id=prescription.id,
            product_id=product_id,
            quantity=quantity,
            usage_instructions=str(item_row.get('usage_instructions', '')) if pd.notna(item_row.get('usage_instructions')) else None
        )
        db.add(item)
        
        # Stok güncelle
        update_stock(db, product_id, -quantity, products_cache)
    
    return prescription


def update_stock(db: Session, product_id: int, quantity_change: int, products_cache: dict):
    """Stoku güncelle ve gerekirse uyarı oluştur"""
    # Mevcut stoku al
    latest_stock = db.query(StockRecord).filter(
        StockRecord.product_id == product_id
    ).order_by(StockRecord.created_at.desc()).first()
    
    current_stock = latest_stock.quantity if latest_stock else 0
    new_stock = current_stock + quantity_change
    
    # Yeni stok kaydı ekle
    stock_record = StockRecord(
        product_id=product_id,
        quantity=new_stock,
        source="prescription"
    )
    db.add(stock_record)
    
    # Ürün bilgisini cache'den al
    if product_id not in products_cache:
        product = db.query(Product).filter(Product.id == product_id).first()
        products_cache[product_id] = product
    else:
        product = products_cache[product_id]
    
    # Eşik kontrolü - uyarı oluştur
    if new_stock <= product.alert_threshold:
        # Önce aynı ürün için aktif uyarı var mı kontrol et
        existing_alert = db.query(Alert).filter(
            Alert.product_id == product_id,
            Alert.alert_type == "low_stock",
            Alert.is_active == True
        ).first()
        
        if not existing_alert:
            severity = "high" if new_stock <= product.alert_threshold * 0.3 else \
                       "medium" if new_stock <= product.alert_threshold * 0.6 else "low"
            
            alert = Alert(
                product_id=product_id,
                alert_type="low_stock",
                severity=severity,
                payload={
                    "current_stock": new_stock,
                    "alert_threshold": product.alert_threshold,
                    "product_name": product.name,
                    "message": f"{product.name} stoğu kritik seviyede! Mevcut: {new_stock}, Eşik: {product.alert_threshold}"
                },
                is_active=True,
                acknowledged=False
            )
            db.add(alert)


def run_ai_analysis(db: Session, batch_number: int, patients_processed: int):
    """Her 50 hastada bir AI analizi yap"""
    print(f"\n{'='*60}")
    print(f"🤖 AI ANALİZİ - Batch #{batch_number}")
    print(f"{'='*60}")
    
    # Son 50 hastanın istatistikleri
    recent_patients = db.query(Patient).order_by(Patient.id.desc()).limit(50).all()
    
    # Kronik hastalık analizi
    all_diseases = []
    for patient in recent_patients:
        if patient.chronic_diseases:
            all_diseases.extend(patient.chronic_diseases)
    
    disease_counts = {}
    for disease in all_diseases:
        disease_counts[disease] = disease_counts.get(disease, 0) + 1
    
    # Yaş dağılımı
    ages = []
    for patient in recent_patients:
        try:
            birth_year = int(patient.birth_date.split('-')[0])
            age = datetime.now().year - birth_year
            ages.append(age)
        except:
            pass
    
    avg_age = sum(ages) / len(ages) if ages else 0
    
    # Stok durumu analizi
    products_with_stock = db.query(
        Product, 
        func.max(StockRecord.quantity).label('current_stock')
    ).join(
        StockRecord,
        Product.id == StockRecord.product_id
    ).group_by(Product.id).all()
    
    critical_count = sum(1 for product, stock in products_with_stock if stock <= product.alert_threshold)
    
    print(f"\n📊 İSTATİSTİKLER")
    print(f"     • Analiz Edilen Hasta: {len(recent_patients)}")
    print(f"     • Ortalama Yaş: {avg_age:.1f}")
    print(f"     • En Yaygın Hastalıklar: {list(sorted(disease_counts.items(), key=lambda x: x[1], reverse=True)[:3])}")
    print(f"     • Kritik Stok Sayısı: {critical_count}")
    
    # Son 50 reçetede en çok satılan ilaçlar
    recent_prescriptions = db.query(Prescription).order_by(Prescription.id.desc()).limit(50).all()
    prescription_ids = [p.id for p in recent_prescriptions]
    
    top_products = db.query(
        Product.name,
        func.sum(PrescriptionItem.quantity).label('total_quantity')
    ).join(
        PrescriptionItem,
        Product.id == PrescriptionItem.product_id
    ).filter(
        PrescriptionItem.prescription_id.in_(prescription_ids)
    ).group_by(
        Product.name
    ).order_by(
        func.sum(PrescriptionItem.quantity).desc()
    ).limit(5).all()
    
    print(f"\n💊 EN ÇOK SATILAN İLAÇLAR (Son 50 Reçete)")
    for product_name, quantity in top_products:
        print(f"     • {product_name}: {quantity} adet")
    
    print(f"\n{'='*60}")
    
    # Alert oluştur
    alert = Alert(
        product_id=None,
        pharmacy_id=None,
        alert_type="ai_analysis",
        severity="low",
        payload={
            "batch_number": batch_number,
            "patients_analyzed": len(recent_patients),
            "total_patients": patients_processed,
            "avg_age": round(avg_age, 1),
            "top_diseases": list(sorted(disease_counts.items(), key=lambda x: x[1], reverse=True)[:5]),
            "critical_stock_count": critical_count,
            "top_products": [(name, int(qty)) for name, qty in top_products],
            "message": f"Batch #{batch_number} analizi tamamlandı. {len(recent_patients)} hasta profili, {critical_count} kritik stok uyarısı."
        },
        is_active=True,
        acknowledged=False
    )
    db.add(alert)
    db.commit()


def main():
    print("=" * 60)
    print("🏥 GERÇEK ZAMANLI ECZANE SİMÜLASYONU V2")
    print("=" * 60)
    print("Bu işlem gerçek bir eczane gibi hastaları ve reçetelerini")
    print("sırayla işleyecek ve stokları güncelleyecektir.")
    print("Her 50 hastada bir AI analizi yapılacaktır.")
    print("=" * 60)
    
    db: Session = SessionLocal()
    products_cache = {}
    patient_tc_cache = set()  # İşlenen hastaları takip et
    
    try:
        # CSV dosyalarını yükle
        print("\n📂 CSV dosyaları yükleniyor...")
        patients_df, prescriptions_df, items_df = load_data_from_csv()
        
        print(f"✓ {len(patients_df)} hasta")
        print(f"✓ {len(prescriptions_df)} reçete")
        print(f"✓ {len(items_df)} reçete kalemi")
        
        # Reçeteleri karıştır (gerçek eczane simülasyonu)
        prescriptions_df = prescriptions_df.sample(frac=1).reset_index(drop=True)
        
        patients_processed = 0
        prescriptions_processed = 0
        batch_number = 0
        
        print("\n🚀 Simülasyon başlıyor...\n")
        
        for idx, prescription_row in prescriptions_df.iterrows():
            # Reçete bilgilerini dict'e çevir
            prescription_dict = {
                'prescription_no': str(prescription_row['prescription_no']),
                'patient_tc_no': str(prescription_row['patient_tc_no']),
                'doctor_name': str(prescription_row['doctor_name']) if pd.notna(prescription_row['doctor_name']) else "Bilinmeyen Doktor",
                'diagnosis': str(prescription_row['diagnosis']) if pd.notna(prescription_row['diagnosis']) else "Genel Tedavi",
                'prescription_date': str(prescription_row['prescription_date']),
                'hospital': str(prescription_row['hospital']) if pd.notna(prescription_row['hospital']) else None,
                'notes': None
            }
            
            # Bu reçetenin hastasını bul
            patient_tc_no = prescription_dict['patient_tc_no']
            patient_csv_row = patients_df[patients_df['tc_no'] == int(patient_tc_no)].iloc[0]
            
            # Hasta verilerini dict'e çevir
            patient_dict = {
                'tc_no': patient_tc_no,
                'first_name': str(patient_csv_row['first_name']),
                'last_name': str(patient_csv_row['last_name']),
                'birth_date': str(patient_csv_row['birth_date']),
                'phone': patient_csv_row.get('phone'),
                'email': patient_csv_row.get('email'),
                'blood_type': patient_csv_row.get('blood_type'),
                'chronic_diseases': patient_csv_row.get('chronic_diseases'),
                'allergies': patient_csv_row.get('allergies')
            }
            
            # Hastayı al veya oluştur
            patient, is_new = get_or_create_patient(db, patient_dict)
            
            # Yeni hastaysa sayacı artır
            if is_new:
                patients_processed += 1
            
            # Reçeteyi işle
            process_prescription(db, prescription_dict, patient, items_df, products_cache)
            prescriptions_processed += 1
            
            # Her reçetede commit
            db.commit()
            
            # İlerleme göster
            if prescriptions_processed % 50 == 0:
                print(f"⏳ {prescriptions_processed}/{len(prescriptions_df)} reçete işlendi... "
                      f"({patients_processed} hasta)")
            
            # Her 50 hastada bir AI analizi yap
            if patients_processed > 0 and patients_processed % 50 == 0 and is_new:
                batch_number += 1
                run_ai_analysis(db, batch_number, patients_processed)
        
        # Son batch analizi
        if patients_processed % 50 != 0 and patients_processed > 0:
            batch_number += 1
            run_ai_analysis(db, batch_number, patients_processed)
        
        print(f"\n{'='*60}")
        print(f"✅ SİMÜLASYON TAMAMLANDI!")
        print(f"{'='*60}")
        print(f"👥 Toplam İşlenen Hasta: {patients_processed}")
        print(f"📋 Toplam İşlenen Reçete: {prescriptions_processed}")
        print(f"🤖 Toplam AI Analizi: {batch_number}")
        print(f"\n🌐 Dashboard: http://localhost:3000")
        
    except Exception as e:
        print(f"\n❌ Hata: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
