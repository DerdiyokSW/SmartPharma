#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
2065+ kayıtlık kapsamlı eczane verisi oluşturur
- Hastalar (2065+)
- Ürünler/İlaçlar (200+)
- Reçeteler (2500+)
- Reçete Kalemleri (5000+)
"""

import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

# Türkçe İsimler
FIRST_NAMES = [
    "Ahmet", "Mehmet", "Mustafa", "Ali", "Hüseyin", "Hasan", "İbrahim", "Yusuf", "Ömer", "Fatih",
    "Ayşe", "Fatma", "Emine", "Hatice", "Zeynep", "Elif", "Meryem", "Hanife", "Aysel", "Havva",
    "Ramazan", "İsmail", "Abdullah", "Osman", "Süleyman", "Salih", "Murat", "Kemal", "Cemil", "Yaşar",
    "Şerife", "Fadime", "Nezahat", "Halime", "Havva", "Hacer", "Sakine", "Esma", "Zeliha", "Nazmiye",
    "Can", "Ege", "Deniz", "Yiğit", "Efe", "Kaan", "Kerem", "Berk", "Arda", "Emir",
    "Selin", "Ece", "Defne", "Ada", "Ela", "Aslı", "Aysun", "Ebru", "Gül", "Derya",
    "Burak", "Onur", "Tolga", "Serkan", "Emre", "Barış", "Volkan", "Taner", "Erhan", "Serdar",
    "Aylin", "Burcu", "Cansu", "Gamze", "Pınar", "Sevgi", "Sibel", "Tuğba", "Yasemin", "Özge",
    "Recep", "Bekir", "Veli", "Hamza", "Yunus", "Musa", "İsa", "Davut", "Süleyman", "Yakup",
    "Zehra", "Rabiye", "Rukiye", "Hacer", "Aynur", "Gülten", "Münevver", "Şenay", "Nurten", "Safiye"
]

LAST_NAMES = [
    "Yılmaz", "Kaya", "Demir", "Çelik", "Şahin", "Yıldız", "Yıldırım", "Öztürk", "Aydın", "Özdemir",
    "Arslan", "Doğan", "Kılıç", "Aslan", "Çetin", "Kara", "Koç", "Kurt", "Özkan", "Şimşek",
    "Erdoğan", "Polat", "Aksoy", "Güneş", "Kaplan", "Keskin", "Akgül", "Avcı", "Karaca", "Şen",
    "Tekin", "Bulut", "Tunca", "Akın", "Özmen", "Acar", "Güler", "Bozkurt", "Çiftçi", "Ateş",
    "Ayhan", "Başar", "Candan", "Dinç", "Erdem", "Güven", "Işık", "Kartal", "Özer", "Sarı",
    "Taş", "Uysal", "Vural", "Yazıcı", "Bayrak", "Can", "Dağ", "Eren", "Öz", "Tan"
]

# Türkçe İlaç/Ürün İsimleri (Gerçek ve Gerçekçi)
MEDICINES = [
    # Ağrı Kesiciler
    "Parol 500 mg", "Minoset 500 mg", "Aferin 500 mg", "Apranax 275 mg", "Apranax Forte 550 mg",
    "Majezik 100 mg", "Majezik Forte 200 mg", "Cataflam 50 mg", "Voltaren 50 mg", "Arveles 25 mg",
    "Miflonid 100 mg", "Demarin 500 mg", "Vermidon 500 mg", "Nurofen 400 mg", "Dolven 600 mg",
    
    # Antibiyotikler
    "Augmentin 1000 mg", "Augmentin BD 1000 mg", "Clavumax BD 1000 mg", "Orcin 500 mg", "Zinnat 500 mg",
    "Cefaks 500 mg", "Amosilin 500 mg", "Largopen 1000 mg", "Isocillin 1000000 IU", "Duocid 875/125 mg",
    "Cefdinir 300 mg", "Spektramox 1000 mg", "Ospamox 1000 mg", "Zerrsox 1000 mg", "Klamoks 1000 mg",
    
    # Soğuk Algınlığı & Grip
    "Gripin", "Aferin Grip", "Cofex", "Decolan", "Fervex", "Theraflu", "Coldrex",
    "Narin", "Coraspin C", "Paraflu", "Prospan Öksürük Şurubu", "Sinecod Damla", "Mucolysin Şurup",
    
    # Mide İlaçları
    "Lansor 30 mg", "Nexium 40 mg", "Controloc 40 mg", "Pantpas 40 mg", "Losec 20 mg",
    "Ranitab 150 mg", "Gaviscon Süspansiyon", "Talcid 500 mg", "Rennie", "Gastrex",
    
    # Tansiyon İlaçları
    "Coversyl 5 mg", "Norvasc 5 mg", "Concor 5 mg", "Dilatrend 25 mg", "Exforge 5/160 mg",
    "Blopress 16 mg", "Pritor 40 mg", "Atacand 16 mg", "Micardis Plus 80/12.5 mg", "Karvea 150 mg",
    
    # Kolesterol İlaçları
    "Lipitor 20 mg", "Crestor 10 mg", "Lipidil 200 mg", "Sortis 20 mg", "Atorvasterol 20 mg",
    
    # Şeker İlaçları
    "Glucophage 1000 mg", "Dianorm-M 850 mg", "Amaryl 2 mg", "Januvia 100 mg", "Galvus 50 mg",
    "Glucotrol XL 10 mg", "Diamicron MR 60 mg", "Metfogamma 1000 mg", "Glifor 850 mg",
    
    # Tiroid
    "Levothroid 100 mcg", "Tefor 50 mcg", "Levotiron 75 mcg", "Euthyrox 100 mcg",
    
    # Vitamin & Takviyeler
    "Calibra 1000 IU D3", "Devit-3 1000 IU", "Vigantol 1000 IU", "Magnezyum B6", "Ferro Sanol",
    "Multibionta", "Supradyn", "Centrum", "Berocca", "Redoxon", "Vitamin C 1000 mg",
    "Coenzyme Q10", "Omega-3", "Kalsiyum Magnezyum Çinko", "B-Complex",
    
    # Alerji
    "Aerius 5 mg", "Zyrtec 10 mg", "Telfast 120 mg", "Claritin 10 mg", "Xyzal 5 mg",
    "Avamys Nazal Sprey", "Nasonex Nazal Sprey", "Allergodil Nazal Sprey",
    
    # Göz Damlaları
    "Refresh Tears", "Systane Ultra", "Refresh Plus", "Cationorm", "Blink",
    
    # Tansiyon & Kalp
    "Ecopirin 100 mg", "Coraspin 100 mg", "Plavix 75 mg", "Clexane 0.4 mL", "Delix 5 mg",
    
    # Antidepresan & Psikolojik
    "Cipralex 10 mg", "Lustral 50 mg", "Xanax 0.5 mg", "Prozac 20 mg", "Zoloft 50 mg",
    "Anafranil 25 mg", "Faverin 100 mg", "Edronax 4 mg",
    
    # Uyku
    "Stilnox 10 mg", "Dormicum 15 mg", "Atarax 25 mg",
    
    # Romatizma
    "Salazopyrin 500 mg", "Methotrexate 10 mg", "Plaquenil 200 mg", "Arava 20 mg",
    
    # Epilepsi
    "Tegretol 200 mg", "Depakin 500 mg", "Lamictal 100 mg", "Keppra 500 mg",
    
    # Hormon
    "Diane 35", "Yasmin", "Climara Bant", "Estrofem 2 mg",
    
    # Diğer
    "Asist 600 mg", "Sudafed", "Aferin Sinus", "Reflor", "Probiotic",
    "Voltaren Jel", "Fastum Jel", "Moov Krem", "Faktu", "Proctolog",
    "Ventolin İnhaler", "Seretide Diskus", "Spiriva", "Symbicort Turbuhaler"
]

# Kategoriler
CATEGORIES = {
    "Parol": "Ağrı Kesici", "Minoset": "Ağrı Kesici", "Aferin": "Ağrı Kesici", "Apranax": "Ağrı Kesici",
    "Majezik": "Ağrı Kesici", "Cataflam": "Ağrı Kesici", "Voltaren": "Ağrı Kesici", "Arveles": "Ağrı Kesici",
    "Augmentin": "Antibiyotik", "Clavumax": "Antibiyotik", "Orcin": "Antibiyotik", "Zinnat": "Antibiyotik",
    "Gripin": "Soğuk Algınlığı", "Cofex": "Soğuk Algınlığı", "Decolan": "Soğuk Algınlığı", "Fervex": "Soğuk Algınlığı",
    "Lansor": "Mide İlacı", "Nexium": "Mide İlacı", "Controloc": "Mide İlacı", "Gaviscon": "Mide İlacı",
    "Coversyl": "Tansiyon", "Norvasc": "Tansiyon", "Concor": "Tansiyon", "Exforge": "Tansiyon",
    "Lipitor": "Kolesterol", "Crestor": "Kolesterol", "Sortis": "Kolesterol",
    "Glucophage": "Diyabet", "Amaryl": "Diyabet", "Januvia": "Diyabet", "Galvus": "Diyabet",
    "Calibra": "Vitamin", "Devit": "Vitamin", "Vigantol": "Vitamin", "Magnezyum": "Vitamin",
    "Aerius": "Alerji", "Zyrtec": "Alerji", "Telfast": "Alerji", "Claritin": "Alerji",
    "Cipralex": "Antidepresan", "Lustral": "Antidepresan", "Xanax": "Anksiyolitik", "Prozac": "Antidepresan",
}

def get_category(medicine_name):
    """İlaç ismine göre kategori bul"""
    for key, category in CATEGORIES.items():
        if key in medicine_name:
            return category
    return "Diğer"

# Kronik Hastalıklar
CHRONIC_DISEASES = [
    None, None, None, None,  # Çoğu kişide kronik hastalık yok
    "Hipertansiyon", "Diyabet Tip 2", "Diyabet Tip 1", "Astım", "KOAH",
    "Koroner Arter Hastalığı", "Romatoid Artrit", "Hipotiroidi", "Hipertiroidi",
    "Osteoporoz", "Migren", "Epilepsi", "Kronik Böbrek Yetmezliği",
    "Hipertansiyon, Diyabet", "Astım, Alerji", "Hipertansiyon, Kalp Hastalığı"
]

# Alerjiler
ALLERGIES = [
    None, None, None, None, None,  # Çoğu kişide alerji yok
    "Penisilin", "Polen", "Toz", "Kedi Tüyü", "Bahar Alerjisi",
    "Sulfa İlaçları", "Aspirin", "Fındık", "Süt Ürünleri", "Yumurta"
]

# Kan Grupları
BLOOD_TYPES = ["A Rh+", "A Rh-", "B Rh+", "B Rh-", "AB Rh+", "AB Rh-", "0 Rh+", "0 Rh-"]

# Doktor İsimleri
DOCTORS = [
    "Dr. Ahmet Yılmaz", "Dr. Mehmet Kaya", "Dr. Ayşe Demir", "Dr. Fatma Çelik",
    "Dr. Ali Şahin", "Dr. Zeynep Yıldız", "Dr. Mustafa Öztürk", "Dr. Elif Aydın",
    "Dr. Hüseyin Arslan", "Dr. Hatice Doğan", "Dr. İbrahim Kılıç", "Dr. Emine Aslan",
    "Dr. Hasan Çetin", "Dr. Meryem Kara", "Uzm. Dr. Ömer Koç", "Uzm. Dr. Hanife Kurt",
    "Prof. Dr. Ramazan Erdoğan", "Prof. Dr. Şerife Polat", "Doç. Dr. Yusuf Aksoy",
    "Op. Dr. Kemal Güneş", "Op. Dr. Fatih Kaplan", "Uz. Dr. Cemil Keskin"
]

# Hastaneler
HOSPITALS = [
    "İstanbul Eğitim ve Araştırma Hastanesi", "Ankara Şehir Hastanesi", "İzmir Atatürk Eğitim ve Araştırma Hastanesi",
    "Hacettepe Üniversitesi Hastanesi", "Gazi Üniversitesi Hastanesi", "Ege Üniversitesi Hastanesi",
    "Marmara Üniversitesi Hastanesi", "İstanbul Üniversitesi Cerrahpaşa Hastanesi",
    "Ankara Numune Hastanesi", "Başkent Üniversitesi Hastanesi", "Acıbadem Hastanesi",
    "Memorial Hastanesi", "Medicana Hastanesi", "Liv Hospital", "American Hospital",
    "Özel Anadolu Hastanesi", "Özel Medistate Hastanesi", "Florence Nightingale Hastanesi"
]

# Tanılar
DIAGNOSES = [
    "Üst Solunum Yolu Enfeksiyonu", "Akut Bronşit", "Grip", "Farenjit", "Tonsillitis",
    "Sinüzit", "Otitis Media", "İdrar Yolu Enfeksiyonu", "Gastrit", "Peptik Ülser",
    "GERD", "Hipertansiyon", "Tip 2 Diyabet", "Astım Atağı", "Migren",
    "Baş Ağrısı", "Bel Ağrısı", "Kas-İskelet Sistemi Ağrısı", "Alerji", "Dermatit",
    "Hiperlipidemi", "Anemi", "Vitamin D Eksikliği", "Anksiyete Bozukluğu", "Depresyon",
    "Uyku Bozukluğu", "Kronik Obstrüktif Akciğer Hastalığı", "Koroner Arter Hastalığı",
    "Kalp Yetmezliği", "Ritm Bozukluğu", "Romatoid Artrit", "Osteoartrit",
    "Hipotiroidi", "Hipertiroidi", "Osteoporoz", "Epilepsi", "Parkinson Hastalığı"
]


def generate_tc_no():
    """Rastgele 11 haneli TC kimlik numarası oluştur"""
    return ''.join([str(random.randint(0, 9)) for _ in range(11)])


def generate_phone():
    """Türk telefon numarası oluştur"""
    return f"05{random.randint(300000000, 599999999)}"


def generate_barcode():
    """Barkod oluştur"""
    return ''.join([str(random.randint(0, 9)) for _ in range(13)])


def random_date(start_year=2023, end_year=2025):
    """Rastgele tarih oluştur"""
    start = datetime(start_year, 1, 1)
    end = datetime(end_year, 12, 31)
    delta = end - start
    random_days = random.randint(0, delta.days)
    return start + timedelta(days=random_days)


def random_birth_date():
    """Rastgele doğum tarihi (18-90 yaş arası)"""
    year = random.randint(1935, 2007)
    month = random.randint(1, 12)
    day = random.randint(1, 28)
    return datetime(year, month, day)


def generate_products(count=200):
    """Ürün verilerini oluştur"""
    print(f"\n📦 {count} ürün oluşturuluyor...")
    
    products = []
    used_barcodes = set()
    
    for medicine in MEDICINES[:count]:
        barcode = generate_barcode()
        while barcode in used_barcodes:
            barcode = generate_barcode()
        used_barcodes.add(barcode)
        
        category = get_category(medicine)
        unit_price = round(random.uniform(5.0, 250.0), 2)
        stock_quantity = random.randint(10, 500)
        alert_threshold = random.randint(10, 50)
        
        products.append({
            'barcode': barcode,
            'name': medicine,
            'category': category,
            'unit_price': unit_price,
            'stock_quantity': stock_quantity,
            'alert_threshold': alert_threshold
        })
    
    return products


def generate_patients(count=2065):
    """Hasta verilerini oluştur"""
    print(f"\n👥 {count} hasta oluşturuluyor...")
    
    patients = []
    used_tc_nos = set()
    
    for i in range(count):
        tc_no = generate_tc_no()
        while tc_no in used_tc_nos:
            tc_no = generate_tc_no()
        used_tc_nos.add(tc_no)
        
        first_name = random.choice(FIRST_NAMES)
        last_name = random.choice(LAST_NAMES)
        birth_date = random_birth_date()
        phone = generate_phone() if random.random() > 0.1 else ""
        email = f"{first_name.lower()}.{last_name.lower()}@email.com" if random.random() > 0.3 else ""
        blood_type = random.choice(BLOOD_TYPES) if random.random() > 0.2 else ""
        chronic_diseases = random.choice(CHRONIC_DISEASES) or ""
        allergies = random.choice(ALLERGIES) or ""
        
        patients.append({
            'tc_no': tc_no,
            'first_name': first_name,
            'last_name': last_name,
            'birth_date': birth_date.strftime('%Y-%m-%d'),
            'phone': phone,
            'email': email,
            'blood_type': blood_type,
            'chronic_diseases': chronic_diseases,
            'allergies': allergies
        })
        
        if (i + 1) % 500 == 0:
            print(f"  ✅ {i + 1} hasta oluşturuldu")
    
    return patients


def generate_prescriptions_and_items(patients, products, prescription_count=2500):
    """Reçete ve reçete kalemlerini oluştur"""
    print(f"\n📋 {prescription_count} reçete oluşturuluyor...")
    
    prescriptions = []
    prescription_items = []
    used_prescription_nos = set()
    
    for i in range(prescription_count):
        # Reçete numarası
        prescription_no = f"RCT{datetime.now().year}{str(i+1).zfill(6)}"
        while prescription_no in used_prescription_nos:
            prescription_no = f"RCT{datetime.now().year}{str(random.randint(1, 999999)).zfill(6)}"
        used_prescription_nos.add(prescription_no)
        
        # Rastgele hasta seç
        patient = random.choice(patients)
        
        # Reçete bilgileri
        prescription_date = random_date(2024, 2025)
        doctor_name = random.choice(DOCTORS)
        hospital = random.choice(HOSPITALS) if random.random() > 0.2 else ""
        diagnosis = random.choice(DIAGNOSES) if random.random() > 0.1 else ""
        is_fulfilled = random.choice([0, 1])
        
        prescriptions.append({
            'prescription_no': prescription_no,
            'patient_tc_no': patient['tc_no'],
            'doctor_name': doctor_name,
            'hospital': hospital,
            'diagnosis': diagnosis,
            'prescription_date': prescription_date.strftime('%Y-%m-%d %H:%M:%S'),
            'is_fulfilled': is_fulfilled
        })
        
        # Bu reçete için 1-5 arası ilaç ekle
        item_count = random.randint(1, 5)
        selected_products = random.sample(products, min(item_count, len(products)))
        
        for product in selected_products:
            quantity = random.randint(1, 3)
            dosage = random.choice([
                "1x1", "2x1", "3x1", "1x2", "2x2", "3x2",
                "Günde 1 kez", "Günde 2 kez", "Günde 3 kez",
                "Sabah akşam", "Aç karnına", "Tok karnına"
            ]) if random.random() > 0.2 else ""
            duration_days = random.choice([7, 10, 14, 21, 30, 60, 90]) if random.random() > 0.1 else ""
            usage_instructions = random.choice([
                "Yemeklerden sonra alınız",
                "Sabah aç karnına alınız",
                "Bol su ile alınız",
                "Gün aşırı alınız",
                "Doktor önerisi doğrultusunda kullanınız"
            ]) if random.random() > 0.3 else ""
            
            prescription_items.append({
                'prescription_no': prescription_no,
                'product_barcode': product['barcode'],
                'quantity': quantity,
                'dosage': dosage,
                'duration_days': duration_days,
                'usage_instructions': usage_instructions
            })
        
        if (i + 1) % 500 == 0:
            print(f"  ✅ {i + 1} reçete oluşturuldu")
    
    return prescriptions, prescription_items


def save_to_csv(filename, data, fieldnames):
    """CSV dosyasına kaydet"""
    filepath = Path(__file__).parent / filename
    with open(filepath, 'w', encoding='utf-8', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
    print(f"  ✅ {filename} kaydedildi ({len(data)} kayıt)")


def main():
    print("=" * 70)
    print("🏥 SmartPharma - BÜYÜK VERİ SETİ OLUŞTURMA")
    print("=" * 70)
    print("📊 2065+ hasta, 200+ ürün, 2500+ reçete oluşturuluyor...")
    print("⏱️  Bu işlem 10-20 saniye sürebilir...\n")
    
    # 1. Ürünleri oluştur
    products = generate_products(count=len(MEDICINES))
    save_to_csv('eczane_urunler.csv', products, 
                ['barcode', 'name', 'category', 'unit_price', 'stock_quantity', 'alert_threshold'])
    
    # 2. Hastaları oluştur
    patients = generate_patients(count=2065)
    save_to_csv('hastalar.csv', patients,
                ['tc_no', 'first_name', 'last_name', 'birth_date', 'phone', 'email', 
                 'blood_type', 'chronic_diseases', 'allergies'])
    
    # 3. Reçete ve kalemleri oluştur
    prescriptions, prescription_items = generate_prescriptions_and_items(patients, products, 
                                                                          prescription_count=2500)
    save_to_csv('receteler.csv', prescriptions,
                ['prescription_no', 'patient_tc_no', 'doctor_name', 'hospital', 'diagnosis', 
                 'prescription_date', 'is_fulfilled'])
    save_to_csv('recete_kalemleri.csv', prescription_items,
                ['prescription_no', 'product_barcode', 'quantity', 'dosage', 
                 'duration_days', 'usage_instructions'])
    
    print(f"\n{'='*70}")
    print(f"✅ VERİ OLUŞTURMA TAMAMLANDI!")
    print(f"{'='*70}")
    print(f"📦 {len(products)} ürün")
    print(f"👥 {len(patients)} hasta")
    print(f"📋 {len(prescriptions)} reçete")
    print(f"💊 {len(prescription_items)} reçete kalemi")
    print(f"\n🎯 Yapay zeka için {len(patients)} hasta verisi hazır!")
    print(f"🚀 Şimdi load_data.py ile veritabanına yükleyebilirsiniz:")
    print(f"   python sample_data/load_data.py")
    print(f"{'='*70}")


if __name__ == "__main__":
    main()
