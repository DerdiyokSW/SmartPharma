#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Veritabanını sıfırla ve simülasyonu çalıştır
"""

import sys
from pathlib import Path

# Proje kök dizinini sys.path'e ekle
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy.orm import Session
from app.db.database import SessionLocal
from app.db.models import Patient, Prescription, PrescriptionItem, StockRecord, Alert
import subprocess


def clear_data(db: Session):
    """Hasta, reçete, stok ve uyarı verilerini temizle (ürünleri koru)"""
    print("=" * 60)
    print("🗑️  VERİTABANI TEMİZLENİYOR")
    print("=" * 60)
    
    # Cascade delete olacak şekilde sil
    deleted_items = db.query(PrescriptionItem).delete()
    print(f"  ✓ {deleted_items} reçete kalemi silindi")
    
    deleted_prescriptions = db.query(Prescription).delete()
    print(f"  ✓ {deleted_prescriptions} reçete silindi")
    
    deleted_patients = db.query(Patient).delete()
    print(f"  ✓ {deleted_patients} hasta silindi")
    
    deleted_stocks = db.query(StockRecord).delete()
    print(f"  ✓ {deleted_stocks} stok kaydı silindi")
    
    deleted_alerts = db.query(Alert).delete()
    print(f"  ✓ {deleted_alerts} uyarı silindi")
    
    db.commit()
    print("\n✅ Veritabanı temizlendi!")


def run_script(script_name: str):
    """Python scriptini çalıştır"""
    script_path = Path(__file__).parent / script_name
    print(f"\n▶️  {script_name} çalıştırılıyor...")
    print("=" * 60)
    
    result = subprocess.run(
        [sys.executable, str(script_path)],
        capture_output=False,
        text=True
    )
    
    if result.returncode != 0:
        print(f"\n❌ {script_name} başarısız oldu!")
        sys.exit(1)


def main():
    print("=" * 60)
    print("🔄 TAM SİMÜLASYON - Veritabanı Sıfırlama ve Yeniden Yükleme")
    print("=" * 60)
    print("\nBu işlem:")
    print("  1. Tüm hasta, reçete, stok ve uyarı verilerini silecek")
    print("  2. Ürünlere başlangıç stoğu ekleyecek")
    print("  3. Gerçek zamanlı eczane simülasyonu çalıştıracak")
    print("  4. Her 50 hastada bir AI analizi yapacak")
    print("=" * 60)
    
    # Auto-confirm for non-interactive mode
    import sys
    if sys.stdin.isatty():
        response = input("\n⚠️  Devam etmek istiyor musunuz? (E/H): ")
        if response.upper() != 'E':
            print("İşlem iptal edildi.")
            return
    else:
        print("\n✓ Non-interactive mode - otomatik olarak devam ediliyor...")
    
    db: Session = SessionLocal()
    
    try:
        # 1. Veritabanını temizle
        clear_data(db)
        
        # 2. Başlangıç stoklarını oluştur
        run_script("initialize_stock.py")
        
        # 3. Gerçek zamanlı simülasyonu çalıştır
        run_script("realtime_sim_v2.py")
        
        print("\n" + "=" * 60)
        print("🎉 TÜM İŞLEMLER TAMAMLANDI!")
        print("=" * 60)
        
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
