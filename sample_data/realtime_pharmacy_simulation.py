#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gerçek zamanlı eczane simülasyonu:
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
from datetime import datetime, timedelta
import random
import time
import pandas as pd
import os


def load_data_from_csv():
    """CSV dosyalarından veriyi yükle"""
    data_dir = Path(__file__).parent
    
    patients_df = pd.read_csv(data_dir / "hastalar.csv")
    prescriptions_df = pd.read_csv(data_dir / "receteler.csv")
    items_df = pd.read_csv(data_dir / "recete_kalemleri.csv")
    
    return patients_df, prescriptions_df, items_df


def get_or_create_patient(db: Session, patient_data):
    """Hastayı DB'ye ekle veya varsa getir"""
    tc_no = str(patient_data['tc_no'])  # String'e çevir
    existing = db.query(Patient).filter(Patient.tc_no == tc_no).first()
    
    if existing:
        return existing
    
    # Kronik hastalıklar ve alerjileri parse et
    chronic_diseases = []
    if pd.notna(patient_data['chronic_diseases']):
        chronic_diseases = [d.strip() for d in str(patient_data['chronic_diseases']).split(',')]
    
    allergies = []
    if pd.notna(patient_data['allergies']):
        allergies = [a.strip() for a in str(patient_data['allergies']).split(',')]
    
    patient = Patient(
        tc_no=tc_no,
        first_name=str(patient_data['first_name']),
        last_name=str(patient_data['last_name']),
        birth_date=str(patient_data['birth_date']),
        phone=str(patient_data.get('phone', '')),
        email=str(patient_data.get('email', '')),
        blood_type=str(patient_data.get('blood_type', '')),
        chronic_diseases=chronic_diseases if chronic_diseases else None,
        allergies=allergies if allergies else None
    )
    db.add(patient)
    db.flush()
    
    return patient


def process_prescription(db: Session, prescription_data, items_df, products_cache):
    """Reçeteyi işle ve stokları güncelle"""
    # Debug
    print(f"\n[PROCESS_PRESCRIPTION DEBUG]")
    print(f"  prescription_data keys: {prescription_data.keys()}")
    print(f"  prescription_no value: {prescription_data.get('prescription_no', 'KEY NOT FOUND')}")
    
    # Reçeteyi oluştur
    prescription_no = str(prescription_data.get('prescription_no', prescription_data.get('prescription_id', '')))
    prescription = Prescription(
        patient_id=prescription_data['patient_id'],
        prescription_no=prescription_no,
        doctor_name=prescription_data['doctor_name'],
        diagnosis=prescription_data['diagnosis'],
        prescription_date=prescription_data['prescription_date'],
        notes=prescription_data.get('hospital', '')
    )
    db.add(prescription)
    db.flush()
    
    # Reçete kalemlerini işle
    prescription_items = items_df[items_df['prescription_no'] == prescription_no]
    
    for _, item_data in prescription_items.iterrows():
        product_id = int(item_data['product_id'])
        quantity = int(item_data['quantity'])
        
        # Reçete kalemini ekle
        item = PrescriptionItem(
            prescription_id=prescription.id,
            product_id=product_id,
            quantity=quantity,
            usage_instructions=item_data.get('usage_instructions')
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
    ).order_by(StockRecord.timestamp.desc()).first()
    
    if not latest_stock:
        return
    
    # Yeni stok kaydı
    stock_record = StockRecord(
        product_id=product_id,
        quantity=quantity_change,
        source="prescription",
        timestamp=datetime.utcnow()
    )
    db.add(stock_record)
    
    # Yeni stok seviyesi
    new_stock = latest_stock.quantity + quantity_change
    
    # Ürün bilgisi
    if product_id not in products_cache:
        product = db.query(Product).filter(Product.id == product_id).first()
        if product:
            products_cache[product_id] = product
    
    product = products_cache.get(product_id)
    if not product:
        return
    
    # Eğer stok alert_threshold'un altındaysa uyarı oluştur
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
        birth_year = int(patient.birth_date.split('-')[0])
        age = datetime.now().year - birth_year
        ages.append(age)
    
    avg_age = sum(ages) / len(ages) if ages else 0
    
    # Stok durumu
    low_stock_products = db.query(Product, StockRecord).join(
        StockRecord,
        Product.id == StockRecord.product_id
    ).filter(
        StockRecord.timestamp == db.query(func.max(StockRecord.timestamp)).filter(
            StockRecord.product_id == Product.id
        ).scalar_subquery()
    ).all()
    
    critical_count = 0
    for product, stock in low_stock_products:
        total_stock = db.query(func.sum(StockRecord.quantity)).filter(
            StockRecord.product_id == product.id
        ).scalar() or 0
        
        if total_stock <= product.alert_threshold:
            critical_count += 1
    
    # Rapor
    print(f"\n📊 HASTA PROFİL ANALİZİ (Son 50 Hasta)")
    print(f"  👥 Toplam İşlenen Hasta: {patients_processed}")
    print(f"  📅 Ortalama Yaş: {avg_age:.1f}")
    print(f"  🩺 En Yaygın Hastalıklar:")
    for disease, count in sorted(disease_counts.items(), key=lambda x: x[1], reverse=True)[:5]:
        print(f"     • {disease}: {count} hasta")
    
    print(f"\n📦 STOK DURUMU")
    print(f"  ⚠️  Kritik Seviyedeki Ürünler: {critical_count}")
    
    # En çok satılan ürünler (son 50 reçeteden)
    recent_prescriptions = db.query(Prescription).order_by(
        Prescription.id.desc()
    ).limit(50).all()
    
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
            "patients_analyzed": 50,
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
    print("🏥 GERÇEK ZAMANLI ECZANE SİMÜLASYONU")
    print("=" * 60)
    print("Bu işlem gerçek bir eczane gibi hastaları ve reçetelerini")
    print("sırayla işleyecek ve stokları güncelleyecektir.")
    print("Her 50 hastada bir AI analizi yapılacaktır.")
    print("=" * 60)
    
    db: Session = SessionLocal()
    products_cache = {}
    
    try:
        # CSV dosyalarını yükle
        print("\n📂 CSV dosyaları yükleniyor...")
        patients_df, prescriptions_df, items_df = load_data_from_csv()
        
        print(f"✓ {len(patients_df)} hasta")
        print(f"✓ {len(prescriptions_df)} reçete")
        print(f"✓ {len(items_df)} reçete kalemi")
        
        # Reçeteleri tarih sırasına göre karıştır (gerçek eczane simülasyonu)
        prescriptions_df = prescriptions_df.sample(frac=1).reset_index(drop=True)
        
        patients_processed = 0
        prescriptions_processed = 0
        batch_number = 0
        
        print("\n🚀 Simülasyon başlıyor...\n")
        
        for idx, prescription_data in prescriptions_df.iterrows():
            # Hastayı al veya oluştur
            patient_tc_no = prescription_data['patient_tc_no']
            patient_csv_data = patients_df[patients_df['tc_no'] == patient_tc_no].iloc[0]
            
            # Debug: İlk 3 reçete için prescription_no'yu kontrol et
            if idx < 3:
                print(f"\n[DEBUG] Reçete #{idx}")
                print(f"  prescription_no: {prescription_data['prescription_no']}")
                print(f"  type: {type(prescription_data['prescription_no'])}")
                print(f"  is_na: {pd.isna(prescription_data['prescription_no'])}")
            
            patient = get_or_create_patient(db, patient_csv_data)
            
            # Yeni hasta mı?
            is_new_patient = patients_processed == db.query(Patient).count() - 1
            
            if is_new_patient:
                patients_processed += 1
            
            # Reçete verilerini güncelle
            prescription_data_dict = {
                'patient_id': patient.id,
                'prescription_no': str(prescription_data['prescription_no']) if pd.notna(prescription_data['prescription_no']) else f"GEN{idx:07d}",
                'doctor_name': str(prescription_data['doctor_name']) if pd.notna(prescription_data['doctor_name']) else "Bilinmeyen Doktor",
                'diagnosis': str(prescription_data['diagnosis']) if pd.notna(prescription_data['diagnosis']) else "Genel Tedavi",
                'prescription_date': str(prescription_data['prescription_date']) if pd.notna(prescription_data['prescription_date']) else datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'hospital': str(prescription_data['hospital']) if pd.notna(prescription_data.get('hospital')) else None
            }
            
            # Debug - ilk iki reçete
            if idx < 2:
                print(f"\n[MAIN LOOP DEBUG] idx={idx}")
                print(f"  prescription_data_dict keys: {list(prescription_data_dict.keys())}")
                print(f"  prescription_no: {prescription_data_dict['prescription_no']}")
            
            # Reçeteyi işle
            process_prescription(db, prescription_data_dict, items_df, products_cache)
            prescriptions_processed += 1
            
            # Her reçetede commit
            db.commit()
            
            # İlerleme göster
            if prescriptions_processed % 10 == 0:
                print(f"⏳ {prescriptions_processed}/{len(prescriptions_df)} reçete işlendi... "
                      f"({patients_processed} hasta)")
            
            # Her 50 hastada bir AI analizi yap
            if patients_processed > 0 and patients_processed % 50 == 0 and is_new_patient:
                batch_number += 1
                run_ai_analysis(db, batch_number, patients_processed)
            
            # Gerçekçi bir gecikme (isteğe bağlı - hızlandırmak için kaldırabilirsiniz)
            # time.sleep(0.01)  # 10ms gecikme
        
        # Son batch analizi
        if patients_processed % 50 != 0:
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
