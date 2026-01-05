# SmartPharma Database Schema

## 📊 Tablolar ve İlişkiler

### 1. **users** (Kullanıcılar)
```sql
id: Integer PRIMARY KEY
email: String(255) UNIQUE NOT NULL
hashed_password: String(255) NOT NULL
is_active: Boolean DEFAULT TRUE
created_at: DateTime
updated_at: DateTime
```
**İlişkiler:** Yok  
**Amaç:** Kimlik doğrulama için kullanıcı hesapları

---

### 2. **products** (Ürünler/İlaçlar)
```sql
id: Integer PRIMARY KEY
barcode: String(255) UNIQUE NOT NULL
name: String(255) NOT NULL
category: String(100)
unit_price: Float
alert_threshold: Integer DEFAULT 10 NOT NULL
created_at: DateTime
updated_at: DateTime
```
**İlişkiler:**
- `stock_records` (1:N) - Stok kayıtları
- `trends` (1:N) - Trend analizleri
- `alerts` (1:N) - Uyarılar
- `recommendations` (1:N) - Öneriler

**Amaç:** Eczane envanterindeki ürünler

---

### 3. **stock_records** (Stok Kayıtları)
```sql
id: Integer PRIMARY KEY
product_id: Integer FK(products.id) NOT NULL CASCADE
quantity: Integer NOT NULL
source: String(100) NOT NULL  # "camera", "manual", "prescription", "delivery"
timestamp: DateTime INDEXED
created_at: DateTime
```
**İlişkiler:**
- `products` (N:1) - Ürün referansı

**Amaç:** Stok değişikliklerinin zaman serisi kaydı  
**ÖNEMLİ:** Güncel stok = En son timestamp'li kayıt

---

### 4. **trend_analyses** (Trend Analizleri)
```sql
id: Integer PRIMARY KEY
product_id: Integer FK(products.id) NOT NULL CASCADE
trend_direction: String(50)  # "up", "down", "stable"
weekly_change: Float  # Yüzdesel değişim
predicted_stockout_days: Integer  # Tükenme tahmini
confidence: Float DEFAULT 0.0  # 0-1 arası
computed_at: DateTime
updated_at: DateTime
```
**İlişkiler:**
- `products` (N:1) - Ürün referansı

**Amaç:** Otomatik hesaplanan trend verileri

---

### 5. **alerts** (Uyarılar)
```sql
id: Integer PRIMARY KEY
product_id: Integer FK(products.id) NULLABLE CASCADE
pharmacy_id: String(100)
alert_type: String(50) NOT NULL  # "low_stock", "trend_risk", "ai_analysis"
severity: String(20) DEFAULT "medium"  # "low", "medium", "high"
payload: JSON  # Ek detaylar
is_active: Boolean DEFAULT TRUE
acknowledged: Boolean DEFAULT FALSE
acknowledged_at: DateTime
created_at: DateTime INDEXED
updated_at: DateTime
```
**İlişkiler:**
- `products` (N:1) - Ürün referansı (nullable AI uyarıları için)

**Amaç:** Kritik durum bildirimleri

---

### 6. **recommendations** (Öneriler)
```sql
id: Integer PRIMARY KEY
product_id: Integer FK(products.id) NOT NULL CASCADE
suggested_quantity: Integer
reason: Text
summary: Text
generated_at: DateTime
```
**İlişkiler:**
- `products` (N:1) - Ürün referansı

**Amaç:** AI tarafından üretilen sipariş önerileri

---

### 7. **webhook_registrations** (Webhook Kayıtları)
```sql
id: Integer PRIMARY KEY
url: String(500) NOT NULL
event_type: String(50) NOT NULL  # "alert.created", "stock.updated"
secret: String(255) NOT NULL
is_active: Boolean DEFAULT TRUE
created_at: DateTime
updated_at: DateTime
```
**İlişkiler:** Yok  
**Amaç:** Harici sistem entegrasyonları

---

### 8. **patients** (Hastalar)
```sql
id: Integer PRIMARY KEY
tc_no: String(11) UNIQUE NOT NULL INDEXED
first_name: String(100) NOT NULL
last_name: String(100) NOT NULL
birth_date: DateTime
phone: String(20)
email: String(255)
address: Text
blood_type: String(10)  # A Rh+, B Rh- vb.
chronic_diseases: Text  # Kronik hastalıklar
allergies: Text  # Alerjiler
created_at: DateTime
updated_at: DateTime
```
**İlişkiler:**
- `prescriptions` (1:N) - Reçeteler

**Amaç:** Müşteri/Hasta kayıtları  
**GDPR:** Hassas sağlık verileri - AI'a gönderilmez

---

### 9. **prescriptions** (Reçeteler)
```sql
id: Integer PRIMARY KEY
patient_id: Integer FK(patients.id) NOT NULL CASCADE
prescription_no: String(50) UNIQUE NOT NULL INDEXED
doctor_name: String(200) NOT NULL
hospital: String(200)
diagnosis: Text  # Teşhis (AI'a gönderilmez)
prescription_date: DateTime
is_fulfilled: Boolean DEFAULT FALSE
fulfilled_at: DateTime
notes: Text
created_at: DateTime
updated_at: DateTime
```
**İlişkiler:**
- `patients` (N:1) - Hasta referansı
- `prescription_items` (1:N) - Reçete kalemleri

**Amaç:** Doktor reçeteleri  
**İş Mantığı:** Reçete karşılandığında `is_fulfilled=TRUE`, stoklar azalır  
**API Response:** `patient_name` field'ı dinamik olarak JOIN ile eklenir (DB'de fiziksel field yok)

---

### 10. **prescription_items** (Reçete Kalemleri)
```sql
id: Integer PRIMARY KEY
prescription_id: Integer FK(prescriptions.id) NOT NULL CASCADE
product_id: Integer FK(products.id) NOT NULL CASCADE
quantity: Integer NOT NULL  # Kutu sayısı
dosage: String(100)  # "Günde 3x1" gibi
duration_days: Integer  # Kullanım süresi
usage_instructions: Text  # Kullanım talimatları
created_at: DateTime
```
**İlişkiler:**
- `prescriptions` (N:1) - Reçete referansı
- `products` (N:1) - Ürün referansı

**Amaç:** Reçetedeki ilaç listesi  
**İş Mantığı:** Her item eklendikten sonra `stock_records` tablosuna yeni kayıt (quantity azaltma)

---

## 🔗 İlişki Diyagramı

```
users (bağımsız)

products ──┬── stock_records (zaman serisi)
           ├── trend_analyses (otomatik hesaplama)
           ├── alerts (bildirimler)
           ├── recommendations (AI önerileri)
           └── prescription_items

patients ── prescriptions ── prescription_items ── products

webhook_registrations (bağımsız)
```

---

## ⚠️ Kritik İş Mantığı Kuralları

### 1. **Stok Güncelleme**
- Güncel stok = `SELECT COALESCE(SUM(quantity), 0) FROM stock_records WHERE product_id=X`
  - **ÖNEMLİ:** Toplamı kullanın, son kaydı değil! (2026-01-02 düzeltildi)
  - stock_records her hareket için +/- kayıt tutar (purchase: +, prescription: -, adjustment: +/-)
- Reçete eklendiğinde: Yeni `stock_record` (quantity = -prescription_item.quantity, source='prescription')
- Manuel ekleme: Yeni `stock_record` (quantity = +added_amount, source='manual')
- Teslimat: Yeni `stock_record` (quantity = +delivered_amount, source='delivery')

### 2. **Uyarı Oluşturma**
```sql
IF (current_stock <= product.alert_threshold) THEN
  CREATE alert (alert_type='low_stock', severity=CASE WHEN stock < threshold/2 THEN 'high' ELSE 'medium')
END IF
```

### 3. **Reçete İşleme**
```python
1. INSERT INTO prescriptions
2. FOR EACH item IN prescription_items:
     INSERT INTO prescription_items
     current_stock = GET latest stock_record
     new_stock = current_stock - item.quantity
     INSERT INTO stock_records (quantity=new_stock, source='prescription')
     IF new_stock <= alert_threshold:
         INSERT INTO alerts
3. UPDATE prescriptions SET is_fulfilled=TRUE, fulfilled_at=NOW()
```

---

## 📈 Analytics Queries

### Güncel Stok Listesi
```sql
SELECT 
    p.name, 
    p.barcode, 
    COALESCE(SUM(sr.quantity), 0) as current_stock,
    p.alert_threshold
FROM products p
LEFT JOIN stock_records sr ON sr.product_id = p.id
GROUP BY p.id, p.name, p.barcode, p.alert_threshold
```

### Kritik Stokta Ürünler
```sql
SELECT 
    p.name, 
    COALESCE(SUM(sr.quantity), 0) as current_stock,
    p.alert_threshold
FROM products p
LEFT JOIN stock_records sr ON sr.product_id = p.id
GROUP BY p.id, p.name, p.alert_threshold
HAVING COALESCE(SUM(sr.quantity), 0) <= p.alert_threshold
```

### Günlük Reçete Trendi
```sql
SELECT DATE(prescription_date), COUNT(*) 
FROM prescriptions 
GROUP BY DATE(prescription_date) 
ORDER BY DATE(prescription_date)
```

### Hasta Demografisi
```sql
SELECT 
    CASE 
        WHEN EXTRACT(YEAR FROM AGE(birth_date)) < 18 THEN '0-17'
        WHEN EXTRACT(YEAR FROM AGE(birth_date)) < 30 THEN '18-29'
        WHEN EXTRACT(YEAR FROM AGE(birth_date)) < 45 THEN '30-44'
        WHEN EXTRACT(YEAR FROM AGE(birth_date)) < 60 THEN '45-59'
        ELSE '60+'
    END as age_group,
    COUNT(*)
FROM patients
GROUP BY age_group
```

---

## 🔒 Güvenlik Notları

1. **Hassas Veriler (AI'a GÖNDERİLMEZ):**
   - `patients.chronic_diseases`
   - `patients.allergies`
   - `patients.blood_type`
   - `prescriptions.diagnosis`

2. **Cascade Delete:**
   - Product silinince → stock_records, trends, alerts, recommendations silinir
   - Patient silinince → prescriptions ve prescription_items silinir
   - Prescription silinince → prescription_items silinir

3. **Index'ler:**
   - `products.barcode` (UNIQUE, arama için)
   - `patients.tc_no` (UNIQUE, hasta bulma için)
   - `prescriptions.prescription_no` (UNIQUE)
   - `stock_records.timestamp` (zaman serisi sorguları için)
   - `alerts.created_at` (sıralama için)

---

## 📊 Mevcut Durum (2026-01-02)

- **521 hasta**
- **201 ürün** (Stok aralığı: 148-398, ortalama: 263)
- **1,380 reçete** (3,374 kalem)
- **195 aktif uyarı**
- **20 kritik stokta ürün** (Analytics'te gösterilen)
- **Stok sistemi:** Gerçekçi azalma trendi (başlangıç stoğu - reçete kullanımı)

### Son Güncellemeler (2026-01-02)
- ✅ Stok hesaplama düzeltildi: `LIMIT 1` → `SUM(quantity)`
- ✅ Analytics grafikleri geliştirildi: 450px yükseklik, detaylı görsel öğeler
- ✅ Analytics zaman aralığı: 30 gün → 90 gün
- ✅ Gerçekçi stok sistemi: Reçete kullanımına göre azalan stoklar
- ✅ Prescriptions API: `patient_name` field'ı eklendi (JOIN ile)
