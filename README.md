# SmartPharma - Eczane Stok Yönetim Sistemi

Eczaneler için akıllı stok yönetimi, trend analizi ve uyarı sistemi sunan entegre bir platform.

## Özellikler

- **Stok Takibi**: Barkod bazlı ürün stok yönetimi
- **Trend Analizi**: Haftalık trendler ve stok tükenmesi tahmini
- **Uyarı Sistemi**: Düşük stok ve trend riski uyarıları
- **AI Özetleri**: OpenAI entegrasyonu ile ürün önerileri
- **Dashboard**: Real-time stok ve uyarı görüntüleme
- **Webhook**: Harici sistemlere olay bildirimleri
- **Idempotency**: ESP32 tekrar gönderimi sorunlarına çözüm

## Proje Yapısı

```
SmartPharma/
├── backend/
│   ├── app/
│   │   ├── core/          # Konfigürasyon ve güvenlik
│   │   ├── db/            # Veritabanı modelleri ve migrasyonlar
│   │   ├── routers/       # API endpoint'leri
│   │   ├── services/      # İş mantığı servisleri
│   │   └── tests/         # Test dosyaları
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── pages/         # React sayfaları
│   │   ├── components/    # React bileşenleri
│   │   ├── api/           # API istemcileri
│   │   └── utils/         # Yardımcı fonksiyonlar
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

## Hızlı Başlangıç

### Gereksinimler

- Docker ve Docker Compose
- Node.js 18+ (lokal geliştirme için)
- Python 3.11+ (lokal geliştirme için)

### Docker ile Çalıştırma

1. Ortam dosyasını oluştur:
```bash
cp .env.example .env
```

2. Docker Compose ile başlat:
```bash
docker-compose up -d
```

3. Veritabanını migrasyonla başlat:
```bash
docker-compose exec backend alembic upgrade head
```

4. Erişim:
- Backend API: http://localhost:8000
- Frontend: http://localhost:3000
- API Docs: http://localhost:8000/docs

### Lokal Geliştirme

#### Backend Setup

```bash
cd backend

# Python ortamını oluştur
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Bağımlılıkları yükle
pip install -r requirements.txt

# Veritabanını başlat (PostgreSQL çalışıyor olmalı)
alembic upgrade head

# Sunucuyu başlat
uvicorn app.main:app --reload
```

#### Frontend Setup

```bash
cd frontend

# Bağımlılıkları yükle
npm install

# Geliştirme sunucusunu başlat
npm run dev
```

## API Endpoints

### Authentication
- `POST /auth/register` - Yeni kullanıcı kaydı
- `POST /auth/login` - Giriş
- `GET /auth/me` - Mevcut kullanıcı bilgileri

### Products
- `POST /products` - Ürün oluştur
- `GET /products` - Tüm ürünleri listele
- `GET /products/{barcode}` - Barkoda göre ürün getir

### Stock
- `POST /stock/update` - Stok güncelle (Idempotency-Key header desteği)
- `GET /stock/{barcode}` - Ürünün stok durumunu getir

### Alerts
- `GET /alerts` - Uyarıları listele
- `POST /alerts/{id}/ack` - Uyarıyı onayla
- `GET /alerts/{id}` - Spesifik uyarıyı getir

### AI
- `POST /ai/summary` - Ürün özeti oluştur (OpenAI ile)

### Integrations
- `POST /integrations/webhook` - Webhook kaydı
- `GET /integrations/webhooks` - Webhook'ları listele
- `DELETE /integrations/webhook/{id}` - Webhook'u sil

### Health
- `GET /health` - Sistem durumu

## Sprint Mimarisi

Proje 13 mikro sprint olarak yapılandırılmıştır:

1. **Sprint 1**: Backend Root Setup (FastAPI, Config, Database)
2. **Sprint 2**: Database Modelleri
3. **Sprint 3**: Alembic Kurulumu
4. **Sprint 4**: JWT Authentication
5. **Sprint 5**: Product CRUD
6. **Sprint 6**: Stock Update API
7. **Sprint 7**: Idempotency Service
8. **Sprint 8**: Trend Service
9. **Sprint 9**: Alert Engine
10. **Sprint 10**: AI Summary (Mock)
11. **Sprint 11**: OpenAI Integration
12. **Sprint 12**: Webhook Dispatcher
13. **Sprint 13**: React Dashboard

## Teknoloji Stack

### Backend
- **Framework**: FastAPI
- **Database**: PostgreSQL
- **Cache**: Redis
- **Auth**: JWT (python-jose)
- **ORM**: SQLAlchemy
- **Migration**: Alembic
- **AI**: OpenAI API

### Frontend
- **Framework**: React 18
- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **HTTP Client**: Axios

### Infrastructure
- **Containerization**: Docker
- **Orchestration**: Docker Compose

## Environment Variables

```env
# Database
DATABASE_URL=postgresql://postgres:password@localhost:5432/smartpharma

# JWT
JWT_SECRET=your-secret-key-change-in-production
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24

# Redis
REDIS_URL=redis://localhost:6379

# OpenAI
OPENAI_API_KEY=sk-xxxx

# Application
DEBUG=True
ENVIRONMENT=development
```

## Önemli Notlar

### Idempotency
Stock update endpoint'ine `Idempotency-Key` header'ı ekleyerek, aynı isteğin birden fazla kez gönderilmesini güvenli hale getirebilirsiniz. Bu özellikle ESP32-CAM gibi cihazlardan kamera görüntüleri işlenirken kritik öneme sahiptir.

```bash
curl -X POST http://localhost:8000/stock/update \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: unique-request-id-123" \
  -d '{
    "product_barcode": "7502230212805",
    "quantity": 45,
    "source": "camera"
  }'
```

### Trend Hesaplama
Trend servisi, stok kayıtlarından otomatik olarak haftalık trendler ve stok tükenmesi tahminleri hesaplar. Cache TTL'si 60 saniyedir.

### Alert Debouncing
Uyarılar 6 saat boyunca debounce edilir. Aynı ürün, eczane ve uyarı tipi kombinasyonu için 6 saat içinde yalnız bir uyarı oluşturulur.

## Geliştirme Rehberi

### Yeni Bir Endpoint Eklemek

1. `routers/schemas.py` içinde Pydantic şeması tanımla
2. `routers/new_feature.py` içinde router oluştur
3. `main.py` içinde router'ı include et
4. Database modellerini güncelle (gerekirse)
5. Migration oluştur (Alembic)

### Yeni Bir Service Eklemek

1. `services/my_service.py` oluştur
2. Ana işlevi implement et
3. Caching destek ekle (opsiyonel)
4. Router'ında kullan

## Testing

```bash
cd backend

# Testleri çalıştır
pytest

# Coverage report ile
pytest --cov=app
```

## Production Deployment

Docker Compose ile production:

```bash
# Build
docker-compose build

# Start
docker-compose up -d

# Run migrations
docker-compose exec backend alembic upgrade head

# Check logs
docker-compose logs -f backend
```

## Sorun Giderme

### Database Bağlantı Hatası
```bash
# PostgreSQL servisi başlıyor mu?
docker-compose ps

# Logs kontrol et
docker-compose logs postgres
```

### Redis Bağlantı Hatası
Sistem otomatik olarak memory fallback'e geçer. Production'da Redis kullanmanız önerilir.

### Frontend API Bağlantısı
`frontend/.env` dosyasında `VITE_API_URL` kontrol edin.

## Lisans

MIT License

## İletişim

Sorularınız için projeyi fork yapıp issue açabilirsiniz.

---

**SmartPharma** - Eczaneler için akıllı stok yönetimi
