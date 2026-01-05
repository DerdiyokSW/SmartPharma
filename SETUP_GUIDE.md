# SmartPharma - Kurulum ve Çalıştırma Kılavuzu

## 1. Sistem Gereksinimleri

- **Python:** 3.9+
- **Node.js:** 18+
- **Docker & Docker Compose:** 20+
- **PostgreSQL:** 15+ (Docker ile sağlanır)
- **Redis:** 7+ (Docker ile sağlanır)

## 2. Hızlı Başlangıç (Docker ile - ÖNERİLEN)

### 2.1 Ortam Dosyasını Hazırla
```bash
cp .env.example .env
# .env dosyasını gerekirse düzenle
```

### 2.2 Projeyi Başlat
```bash
docker-compose up -d
```

Bu komut 4 servisi başlatır:
- **PostgreSQL** (5432): Veritabanı
- **Redis** (6379): Cache ve idempotency
- **Backend FastAPI** (8000): API sunucusu
- **Frontend React** (5173): Web arayüzü

### 2.3 Veritabanı Migrasyonlarını Çalıştır
```bash
docker-compose exec backend alembic upgrade head
```

### 2.4 Erişim
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs (Swagger UI)

---

## 3. Yerel Geliştirme Kurulumu

### 3.1 Backend Kurulumu

```bash
cd backend

# Virtual environment oluştur
python -m venv venv

# Virtual environment'ı aktifleştir
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Bağımlılıkları kur
pip install -r requirements.txt

# .env dosyasını yapılandır
cp ../.env.example .env
```

**Not:** Yerel geliştirme için `DATABASE_URL` ve `REDIS_URL` ayarlarını düzenle:
```
DATABASE_URL=postgresql://postgres:password@localhost:5432/smartpharma
REDIS_URL=redis://localhost:6379/0
```

### 3.2 Frontend Kurulumu

```bash
cd frontend

# Bağımlılıkları kur
npm install

# .env dosyasını oluştur
echo "VITE_API_URL=http://localhost:8000" > .env
```

### 3.3 Veritabanını Başlat

PostgreSQL çalışan bir instance gereklidir. Docker ile başlatabilirsin:

```bash
docker run -d \
  --name smartpharma-db \
  -e POSTGRES_DB=smartpharma \
  -e POSTGRES_PASSWORD=password \
  -p 5432:5432 \
  postgres:15-alpine
```

Redis için:
```bash
docker run -d \
  --name smartpharma-redis \
  -p 6379:6379 \
  redis:7-alpine
```

---

## 4. Uygulamayı Yerel Olarak Çalıştır

### Terminal 1: Backend
```bash
cd backend
source venv/bin/activate  # Windows: venv\Scripts\activate
python -m uvicorn app.main:app --reload
```

Backend şu adreste çalışır: http://localhost:8000

### Terminal 2: Migrasyonları Çalıştır
```bash
cd backend
alembic upgrade head
```

### Terminal 3: Frontend
```bash
cd frontend
npm run dev
```

Frontend şu adreste çalışır: http://localhost:5173

---

## 5. Testleri Çalıştır

### Backend Testleri
```bash
cd backend
pytest tests/

# Coverage raporu ile:
pytest tests/ --cov=app

# Spesifik test dosyası:
pytest tests/test_auth.py -v
```

Test dosyaları:
- `tests/test_auth.py` - Kimlik doğrulama testleri
- `tests/test_products.py` - Ürün CRUD testleri
- `tests/test_stock.py` - Stok işlemleri ve idempotency testleri
- `tests/test_alerts.py` - Alert sistemi testleri

### Frontend Testleri
```bash
cd frontend
npm run test  # Henüz yapılandırılmadı, eklenebilir
```

---

## 6. API Endpoints

### Kimlik Doğrulama (`/auth`)
- `POST /auth/register` - Yeni kullanıcı kayıt
- `POST /auth/login` - Giriş ve token alma
- `GET /auth/me` - Mevcut kullanıcı bilgileri

### Ürünler (`/products`)
- `GET /products` - Tüm ürünleri listele
- `POST /products` - Yeni ürün oluştur
- `GET /products/{barcode}` - Ürünü barcode ile getir
- `PUT /products/{barcode}` - Ürünü güncelle
- `DELETE /products/{barcode}` - Ürünü sil

### Stok (`/stock`)
- `POST /stock/update` - Stok güncelle (Idempotency-Key desteği)
- `GET /stock/{barcode}` - Ürün stok durumunu getir

### Uyarılar (`/alerts`)
- `GET /alerts` - Uyarıları listele (filtrelenebilir)
- `GET /alerts/{id}` - Spesifik uyarı getir
- `POST /alerts/{id}/ack` - Uyarıyı onaylanmış işaretle

### Yapay Zeka (`/ai`)
- `POST /ai/summary` - Ürün özeti oluştur (mock veya OpenAI)

### İntegrasyonlar (`/integrations`)
- `POST /integrations/webhook` - Webhook kayıt et
- `GET /integrations/webhooks` - Webhook listesi
- `DELETE /integrations/webhook/{id}` - Webhook sil

---

## 7. Ortam Değişkenleri

`backend/.env` dosyasında:
```
DATABASE_URL=postgresql://user:password@localhost:5432/smartpharma
JWT_SECRET=your-secret-key-here-change-in-production
REDIS_URL=redis://localhost:6379/0
OPENAI_API_KEY=sk-... (opsiyonel, mock summary kullanılabilir)
DEBUG=true
ENVIRONMENT=development
```

---

## 8. Sorun Giderme

### PostgreSQL bağlantı hatası
```
Error: could not connect to server
```
**Çözüm:** PostgreSQL servisi çalışıyor mu kontrol et, connection string'i doğrula

### Alembic PATH hatası
```
ModuleNotFoundError: No module named 'app'
```
**Çözüm:** Backend klasöründen migrasyonları çalıştır:
```bash
cd backend
alembic upgrade head
```

### Redis hatası (opsiyonel)
Redis çalışmıyorsa sistem bellek caching'ini kullanır. Performans azalabilir ama çalışmaya devam eder.

### Frontend API bağlantı hatası
**Çözüm:** `frontend/.env` dosyasında `VITE_API_URL` doğru ayarlanmış mı kontrol et

---

## 9. Üretim Dağıtımı

### Docker Compose Üretim Modunda
```bash
docker-compose -f docker-compose.yml up -d

# Logs kontrol et
docker-compose logs -f

# Servis sağlıklarını kontrol et
docker-compose ps
```

### Migrasyonları Çalıştır
```bash
docker-compose exec backend python -m alembic upgrade head
```

### Environment Değişkenlerini Ayarla
Üretim ortamı için güçlü değerler kullan:
- `JWT_SECRET`: Uzun, rastgele string
- `DATABASE_URL`: Güvenli PostgreSQL URL
- `ENVIRONMENT`: "production"
- `DEBUG`: false

---

## 10. Proje Yapısı

```
SmartPharma/
├── backend/
│   ├── app/
│   │   ├── core/          # Ayarlar, güvenlik
│   │   ├── db/            # Modeller, migrations
│   │   ├── routers/       # API endpoints
│   │   ├── services/      # İş mantığı
│   │   ├── tests/         # Birim testleri
│   │   └── main.py        # FastAPI uygulaması
│   ├── requirements.txt    # Python bağımlılıkları
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── pages/         # React sayfaları
│   │   ├── components/    # Reusable components
│   │   ├── api/           # API clients
│   │   ├── context/       # React Context
│   │   └── utils/         # Yardımcı functions
│   ├── package.json       # Node bağımlılıkları
│   └── Dockerfile
├── docker-compose.yml     # Multi-container setup
└── .env.example           # Ortam değişkenleri template
```

---

## 11. Geliştirme Tavsiyesi

1. **Backend kod değişiklikleri** sırasında `--reload` bayrağı ile uvicorn çalıştır
2. **Frontend geliştirme** sırasında `npm run dev` kullan (hot reload)
3. **Testleri** sık sık çalıştır: `pytest tests/ -v`
4. **API Docs** sayfasını ziyaret et: http://localhost:8000/docs

---

## 12. Sprint Özeti

✅ **Tamamlanan Sprints:**
- Sprint 1-3: Backend setup, database, migrations
- Sprint 4: JWT authentication
- Sprint 5-6: Product ve Stock APIs
- Sprint 7-9: Idempotency, Trends, Alerts
- Sprint 10-11: AI integration (mock + OpenAI)
- Sprint 12: Webhooks
- Sprint 13: Frontend dashboard

✅ **Tamamlanan Özellikler:**
- Complete REST API with 20+ endpoints
- JWT-based authentication
- Stock management with idempotency
- Alert system with debouncing
- Trend analysis with caching
- AI-powered summaries
- Webhook dispatcher
- React dashboard with real-time alerts
- Docker orchestration
- Comprehensive test suite

---

## 13. İletişim ve Destek

Sorularınız veya sorunlarınız için proje dokümantasyonunu kontrol edin veya GitHub issues açın.

**Happy coding! 🚀**
