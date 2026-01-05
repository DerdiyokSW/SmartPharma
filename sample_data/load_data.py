#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Örnek eczane verilerini veritabanına yükler
- Ürünler
- Hastalar
- Reçeteler
- Reçete Kalemleri
"""

import sys
import csv
import asyncio
from pathlib import Path
from datetime import datetime

# Proje kök dizinini sys.path'e ekle
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy.orm import Session
from app.db.database import SessionLocal, engine, Base
from app.db.models import Product, StockRecord, Patient, Prescription, PrescriptionItem


def load_products(db: Session, csv_path: str):
    """Ürün verilerini yükle"""
    print("\n📦 Ürünler yükleniyor...")
    
    with open(csv_path, 'r', encoding='utf-8') as file:
        csv_reader = csv.DictReader(file)
        
        products_added = 0
        stocks_added = 0
        
        for row in csv_reader:
            # Ürün zaten varsa atla
            existing = db.query(Product).filter(Product.barcode == row['barcode']).first()
            if existing:
                print(f"  ⚠️  Ürün mevcut: {row['name']}")
                continue
            
            # Yeni ürün
            product = Product(
                barcode=row['barcode'],
                name=row['name'],
                category=row['category'],
                unit_price=float(row['unit_price']),
                alert_threshold=int(row['alert_threshold'])
            )
            db.add(product)
            db.flush()
            
            # İlk stok kaydı
            stock = StockRecord(
                product_id=product.id,
                quantity=int(row['stock_quantity']),
                source="initial",
                timestamp=datetime.utcnow()
            )
            db.add(stock)
            
            products_added += 1
            stocks_added += 1
            print(f"  ✅ {product.name} - Stok: {row['stock_quantity']}")
        
        return products_added, stocks_added


def load_patients(db: Session, csv_path: str):
    """Hasta verilerini yükle"""
    print("\n👥 Hastalar yükleniyor...")
    
    with open(csv_path, 'r', encoding='utf-8') as file:
        csv_reader = csv.DictReader(file)
        
        patients_added = 0
        
        for row in csv_reader:
            # Hasta zaten varsa atla
            existing = db.query(Patient).filter(Patient.tc_no == row['tc_no']).first()
            if existing:
                print(f"  ⚠️  Hasta mevcut: {row['first_name']} {row['last_name']}")
                continue
            
            # Yeni hasta
            patient = Patient(
                tc_no=row['tc_no'],
                first_name=row['first_name'],
                last_name=row['last_name'],
                birth_date=datetime.strptime(row['birth_date'], '%Y-%m-%d') if row['birth_date'] else None,
                phone=row['phone'] or None,
                email=row['email'] or None,
                blood_type=row['blood_type'] or None,
                chronic_diseases=row['chronic_diseases'] or None,
                allergies=row['allergies'] or None
            )
            db.add(patient)
            patients_added += 1
            print(f"  ✅ {patient.first_name} {patient.last_name} (TC: {patient.tc_no})")
        
        return patients_added


def load_prescriptions(db: Session, prescriptions_csv: str, items_csv: str):
    """Reçete ve reçete kalemlerini yükle"""
    print("\n📋 Reçeteler yükleniyor...")
    
    prescriptions_added = 0
    items_added = 0
    
    # Önce reçeteleri yükle
    with open(prescriptions_csv, 'r', encoding='utf-8') as file:
        csv_reader = csv.DictReader(file)
        
        for row in csv_reader:
            # Reçete zaten varsa atla
            existing = db.query(Prescription).filter(
                Prescription.prescription_no == row['prescription_no']
            ).first()
            if existing:
                print(f"  ⚠️  Reçete mevcut: {row['prescription_no']}")
                continue
            
            # Hastayı bul
            patient = db.query(Patient).filter(Patient.tc_no == row['patient_tc_no']).first()
            if not patient:
                print(f"  ❌ Hasta bulunamadı: {row['patient_tc_no']}")
                continue
            
            # Yeni reçete
            prescription = Prescription(
                patient_id=patient.id,
                prescription_no=row['prescription_no'],
                doctor_name=row['doctor_name'],
                hospital=row['hospital'] or None,
                diagnosis=row['diagnosis'] or None,
                prescription_date=datetime.strptime(row['prescription_date'], '%Y-%m-%d %H:%M:%S'),
                is_fulfilled=bool(int(row['is_fulfilled']))
            )
            db.add(prescription)
            db.flush()
            prescriptions_added += 1
            print(f"  ✅ {prescription.prescription_no} - {patient.first_name} {patient.last_name}")
    
    # Sonra reçete kalemlerini yükle
    print("\n  📝 Reçete kalemleri yükleniyor...")
    with open(items_csv, 'r', encoding='utf-8') as file:
        csv_reader = csv.DictReader(file)
        
        for row in csv_reader:
            # Reçeteyi bul
            prescription = db.query(Prescription).filter(
                Prescription.prescription_no == row['prescription_no']
            ).first()
            if not prescription:
                print(f"    ❌ Reçete bulunamadı: {row['prescription_no']}")
                continue
            
            # Ürünü bul
            product = db.query(Product).filter(Product.barcode == row['product_barcode']).first()
            if not product:
                print(f"    ❌ Ürün bulunamadı: {row['product_barcode']}")
                continue
            
            # Yeni reçete kalemi
            item = PrescriptionItem(
                prescription_id=prescription.id,
                product_id=product.id,
                quantity=int(row['quantity']),
                dosage=row['dosage'] or None,
                duration_days=int(row['duration_days']) if row['duration_days'] else None,
                usage_instructions=row['usage_instructions'] or None
            )
            db.add(item)
            items_added += 1
            print(f"    ✅ {product.name} x{row['quantity']}")
    
    return prescriptions_added, items_added


def main():
    """Ana fonksiyon"""
    print("=" * 60)
    print("🏥 SmartPharma - Kapsamlı Veri Yükleme")
    print("=" * 60)
    
    # Tabloları oluştur
    Base.metadata.create_all(bind=engine)
    
    db: Session = SessionLocal()
    
    try:
        base_path = Path(__file__).parent
        
        # 1. Ürünleri yükle
        products_added, stocks_added = load_products(
            db, str(base_path / "eczane_urunler.csv")
        )
        db.commit()  # Ürünleri commit et
        print(f"✅ Ürünler commit edildi")
        
        # 2. Hastaları yükle
        patients_added = load_patients(
            db, str(base_path / "hastalar.csv")
        )
        db.commit()  # Hastaları commit et
        print(f"✅ Hastalar commit edildi")
        
        # 3. Reçeteleri ve kalemleri yükle
        prescriptions_added, items_added = load_prescriptions(
            db,
            str(base_path / "receteler.csv"),
            str(base_path / "recete_kalemleri.csv")
        )
        db.commit()  # Reçeteleri commit et
        print(f"✅ Reçeteler commit edildi")
        
        print(f"\n{'='*60}")
        print(f"📊 YÜKLeme ÖZETİ")
        print(f"{'='*60}")
        print(f"✅ {products_added} ürün eklendi")
        print(f"✅ {stocks_added} stok kaydı oluşturuldu")
        print(f"✅ {patients_added} hasta eklendi")
        print(f"✅ {prescriptions_added} reçete eklendi")
        print(f"✅ {items_added} reçete kalemi eklendi")
        print(f"\n🎉 Veri yükleme tamamlandı!")
        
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
