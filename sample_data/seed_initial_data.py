#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Başlangıç verilerini yükle - Simülasyon olmadan temel veriler
"""

import sys
from pathlib import Path
import random

# Proje kök dizinini sys.path'e ekle
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy.orm import Session
from app.db.database import SessionLocal
from app.db.models import Product, StockRecord, Patient, Prescription, PrescriptionItem
from datetime import datetime, timedelta


def seed_basic_data():
    """Temel başlangıç verilerini oluştur"""
    db: Session = SessionLocal()
    
    try:
        print("=" * 60)
        print("🌱 BAŞLANGIÇ VERİLERİ YÜKLENİYOR")
        print("=" * 60)
        
        # 1. Products zaten var - sadece kontrol et
        product_count = db.query(Product).count()
        print(f"\n✓ Ürünler: {product_count} adet")
        
        if product_count == 0:
            print("⚠️  Ürün bulunamadı! Önce products yüklenmelidir.")
            return
        
        # 2. Stok kayıtlarını kontrol et
        stock_count = db.query(StockRecord).count()
        if stock_count == 0:
            print("\n📦 Başlangıç stokları oluşturuluyor...")
            products = db.query(Product).all()
            
            for product in products:
                # Her ürün için rastgele başlangıç stoku
                initial_stock = random.randint(
                    product.alert_threshold * 3,
                    product.alert_threshold * 10
                )
                
                stock_record = StockRecord(
                    product_id=product.id,
                    quantity=initial_stock,
                    source="initial_stock"
                )
                db.add(stock_record)
            
            db.commit()
            print(f"✓ {len(products)} ürün için başlangıç stoğu oluşturuldu")
        else:
            print(f"\n✓ Stok kayıtları: {stock_count} adet")
        
        # 3. Örnek hastalar ekle (eğer yoksa)
        patient_count = db.query(Patient).count()
        if patient_count < 10:
            print("\n👥 Örnek hastalar ekleniyor...")
            
            sample_patients = [
                {
                    "tc_no": "10000000001",
                    "first_name": "Ahmet",
                    "last_name": "Yılmaz",
                    "birth_date": "1980-05-15",
                    "phone": "5551234567",
                    "email": "ahmet.yilmaz@email.com",
                    "blood_type": "A Rh+",
                    "chronic_diseases": ["Hipertansiyon"]
                },
                {
                    "tc_no": "10000000002",
                    "first_name": "Ayşe",
                    "last_name": "Kaya",
                    "birth_date": "1975-08-20",
                    "phone": "5559876543",
                    "email": "ayse.kaya@email.com",
                    "blood_type": "0 Rh+",
                    "chronic_diseases": ["Diyabet"]
                },
                {
                    "tc_no": "10000000003",
                    "first_name": "Mehmet",
                    "last_name": "Demir",
                    "birth_date": "1990-12-10",
                    "phone": "5557778899",
                    "email": "mehmet.demir@email.com",
                    "blood_type": "B Rh-"
                },
                {
                    "tc_no": "10000000004",
                    "first_name": "Fatma",
                    "last_name": "Çelik",
                    "birth_date": "1965-03-25",
                    "phone": "5554445566",
                    "email": "fatma.celik@email.com",
                    "blood_type": "AB Rh+",
                    "chronic_diseases": ["Astım"]
                },
                {
                    "tc_no": "10000000005",
                    "first_name": "Ali",
                    "last_name": "Şahin",
                    "birth_date": "1995-07-18",
                    "phone": "5553332211",
                    "email": "ali.sahin@email.com",
                    "blood_type": "A Rh-"
                }
            ]
            
            for patient_data in sample_patients:
                # Zaten var mı kontrol et
                existing = db.query(Patient).filter(
                    Patient.tc_no == patient_data["tc_no"]
                ).first()
                
                if not existing:
                    patient = Patient(**patient_data)
                    db.add(patient)
            
            db.commit()
            new_count = db.query(Patient).count()
            print(f"✓ {new_count} hasta eklendi")
        else:
            print(f"\n✓ Hastalar: {patient_count} adet")
        
        # 4. Örnek reçeteler ekle (eğer çok az varsa)
        prescription_count = db.query(Prescription).count()
        if prescription_count < 5:
            print("\n📋 Örnek reçeteler oluşturuluyor...")
            
            # İlk 5 hastayı al
            patients = db.query(Patient).limit(5).all()
            # İlk 10 ürünü al
            products = db.query(Product).limit(10).all()
            
            if patients and products:
                for i, patient in enumerate(patients):
                    prescription = Prescription(
                        patient_id=patient.id,
                        prescription_no=f"SEED{datetime.now().strftime('%Y%m%d')}{i+1:03d}",
                        doctor_name=f"Dr. Örnek Doktor {i+1}",
                        hospital="Örnek Hastane",
                        diagnosis="Genel Kontrol",
                        prescription_date=datetime.now() - timedelta(days=random.randint(1, 30))
                    )
                    db.add(prescription)
                    db.flush()
                    
                    # Her reçeteye 2-3 ürün ekle
                    num_items = random.randint(2, 3)
                    selected_products = random.sample(products, min(num_items, len(products)))
                    
                    for product in selected_products:
                        quantity = random.randint(1, 3)
                        
                        # Reçete kalemi
                        item = PrescriptionItem(
                            prescription_id=prescription.id,
                            product_id=product.id,
                            quantity=quantity,
                            usage_instructions="Doktor tavsiyesi üzerine"
                        )
                        db.add(item)
                        
                        # Stok güncelle
                        latest_stock = db.query(StockRecord).filter(
                            StockRecord.product_id == product.id
                        ).order_by(StockRecord.created_at.desc()).first()
                        
                        if latest_stock:
                            new_quantity = latest_stock.quantity - quantity
                            stock_record = StockRecord(
                                product_id=product.id,
                                quantity=new_quantity,
                                source="prescription"
                            )
                            db.add(stock_record)
                
                db.commit()
                new_count = db.query(Prescription).count()
                print(f"✓ {new_count} reçete oluşturuldu")
        else:
            print(f"\n✓ Reçeteler: {prescription_count} adet")
        
        print("\n" + "=" * 60)
        print("✅ BAŞLANGIÇ VERİLERİ YÜKLENDİ")
        print("=" * 60)
        print("\n📊 Özet:")
        print(f"   • Ürünler: {db.query(Product).count()}")
        print(f"   • Stok Kayıtları: {db.query(StockRecord).count()}")
        print(f"   • Hastalar: {db.query(Patient).count()}")
        print(f"   • Reçeteler: {db.query(Prescription).count()}")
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
    seed_basic_data()
