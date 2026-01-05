# 🏥 SmartPharma Proje Kontrol Listesi

## ✅ Başlangıç Kontrolleri

Projeyi çalıştırmadan önce bu kontroller yapılmalıdır:

### System Requirements
- [ ] Python 3.9+ yüklü (backend)
- [ ] Node.js 18+ yüklü (frontend)
- [ ] Docker & Docker Compose yüklü (optional ama recommended)
- [ ] PostgreSQL 15+ (Docker ile veya yerel)
- [ ] Redis 7+ (Docker ile veya yerel)

### Project Files
- [ ] `.env` dosyası mevcut
- [ ] `.env` dosyası konfigüre edilmiş
- [ ] `backend/requirements.txt` mevcut
- [ ] `frontend/package.json` mevcut
- [ ] `docker-compose.yml` mevcut

### Backend Files
- [ ] `backend/app/main.py` mevcut
- [ ] `backend/app/core/config.py` mevcut
- [ ] `backend/app/core/security.py` mevcut
- [ ] `backend/app/db/database.py` mevcut
- [ ] `backend/app/db/models.py` mevcut
- [ ] `backend/app/db/alembic/` dizini mevcut
- [ ] Tüm routers mevcut (auth, products, stock, alerts, ai_summary, integrations)
- [ ] Tüm services mevcut (idempotency, alert_service, trend_service, ai_service, webhook_dispatcher)
- [ ] Test dosyaları mevcut (conftest.py, test_auth.py, test_products.py, test_stock.py, test_alerts.py)

### Frontend Files
- [ ] `frontend/src/App.jsx` mevcut
- [ ] `frontend/src/main.jsx` mevcut
- [ ] `frontend/src/pages/` klasörü ve dosyaları (Dashboard, Login, Register)
- [ ] `frontend/src/components/` klasörü ve dosyaları (AlertCard, PrivateRoute)
- [ ] `frontend/src/api/` klasörü ve dosyaları (auth, alerts, products, stock, trends, client)
- [ ] `frontend/src/context/AuthContext.jsx` mevcut
- [ ] `frontend/.env` mevcut
- [ ] `frontend/index.html` mevcut

### Docker Files
- [ ] `backend/Dockerfile` mevcut
- [ ] `frontend/Dockerfile` mevcut
- [ ] `docker-compose.yml` mevcut
- [ ] `.dockerignore` dosyaları mevcut

### Documentation
- [ ] `README.md` mevcut
- [ ] `SETUP_GUIDE.md` mevcut
- [ ] `API_DOCUMENTATION.md` mevcut
- [ ] `PROJECT_ANALYSIS.md` mevcut
- [ ] `COMPLETION_SUMMARY.md` mevcut

---

## 🚀 Kurulum Adımları

### 1️⃣ Docker ile Kurulum (Recommended)

```bash
# Proje dizinine git
cd SmartPharma

# Ortam dosyasını kontrol et
cat .env

# Services başlat
docker-compose up -d

# Logs kontrol et
docker-compose logs -f

# Migrasyonları çalıştır
docker-compose exec backend alembic upgrade head
```

**Sonrasında erişim noktaları:**
- Frontend: http://localhost:5173
- Backend: http://localhost:8000
- API Docs: http://localhost:8000/docs

### 2️⃣ Yerel Kurulum

#### Backend
```bash
cd backend

# Virtual environment oluştur
python -m venv venv

# Aktifleştir
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Bağımlılıkları kur
pip install -r requirements.txt

# Migrasyonları çalıştır
alembic upgrade head

# Servisi başlat
python -m uvicorn app.main:app --reload
```

#### Frontend
```bash
cd frontend

# Bağımlılıkları kur
npm install

# Development serveri başlat
npm run dev
```

---

## 🧪 Testleri Çalıştırma

```bash
cd backend

# Tüm testleri çalıştır
pytest tests/ -v

# Coverage raporu ile
pytest tests/ --cov=app --cov-report=html

# Spesifik test dosyası
pytest tests/test_auth.py -v

# Spesifik test
pytest tests/test_auth.py::test_register_success -v
```

---

## 📊 Sistem Doğrulama

### Health Check
```bash
# Backend health check
curl http://localhost:8000/health

# Çıktı:
# {"status":"ok","database":"connected","redis":"connected"}
```

### Database Verification
```bash
# Docker kullanıyorsan:
docker-compose exec database psql -U postgres -d smartpharma -c "SELECT COUNT(*) FROM public.user;"

# Yerel kurulum:
psql -U postgres -d smartpharma -c "SELECT COUNT(*) FROM public.user;"
```

### API Tests
```bash
# Register
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"test123"}'

# Response'da access_token al ve şu şekilde kullan:

# Get current user
curl -X GET http://localhost:8000/auth/me \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

---

## 🐛 Sorun Giderme

### PostgreSQL Connection Error
**Problem:** `could not connect to server`
**Çözüm:**
```bash
# Docker ile kontrol et
docker-compose ps

# Database servisi çalışıyor mu?
docker-compose logs database

# Tekrar başlat
docker-compose restart database
```

### Alembic Migration Error
**Problem:** `ModuleNotFoundError: No module named 'app'`
**Çözüm:**
```bash
# Backend klasöründen çalıştır
cd backend
alembic upgrade head
```

### Redis Connection Error
**Problem:** `ConnectionRefusedError: [Errno 111] Connection refused`
**Çözüm:** Redis isteğe bağlıdır. Sistem bellek caching'i kullanır.

### Frontend API Error
**Problem:** `TypeError: Cannot read property 'data' of undefined`
**Çözüm:**
```bash
# frontend/.env dosyasını kontrol et
cat frontend/.env

# VITE_API_URL doğru mu?
# VITE_API_URL=http://localhost:8000
```

### npm install Error
**Problem:** `npm ERR! ERESOLVE unable to resolve dependency tree`
**Çözüm:**
```bash
npm install --legacy-peer-deps
# veya
npm install --force
```

---

## 📝 API Testleri (Postman/cURL)

### Collection Setup
1. **Base URL:** `{{base_url}}`
2. **Default:** `http://localhost:8000`
3. **Headers:**
   - `Content-Type: application/json`
   - `Authorization: Bearer {{token}}`

### Workflow Testi

#### 1. Register
```
POST /auth/register
{
  "email": "demo@smartpharma.com",
  "password": "DemoPass123!"
}
```

#### 2. Login
```
POST /auth/login
{
  "email": "demo@smartpharma.com",
  "password": "DemoPass123!"
}
```
➜ Response'dan `access_token` kopyala

#### 3. Create Product
```
POST /products
Headers: Authorization: Bearer {{token}}
{
  "barcode": "1234567890",
  "name": "Aspirin 500mg",
  "category": "Pain Relief",
  "unit_price": 12.99,
  "alert_threshold": 5
}
```

#### 4. Update Stock
```
POST /stock/update
Headers: 
  Authorization: Bearer {{token}}
  Idempotency-Key: {{$guid}}
{
  "product_barcode": "1234567890",
  "quantity": 100,
  "source": "purchase"
}
```

#### 5. List Alerts
```
GET /alerts?active_only=true
Headers: Authorization: Bearer {{token}}
```

---

## 📱 Frontend Test Akışı

### Test Senaryosu
1. Browser'da http://localhost:5173 aç
2. "Register" sayfasına git
3. Yeni hesap oluştur (email: test@test.com, password: Test123!)
4. Otomatik olarak Dashboard'a yönlendir
5. Uyarılar Real-time olarak güncellenmeli
6. Alert kartlarını tıkla ve onaylandı işaretle

### Checklist
- [ ] Responsive design (telefon/tablet/desktop)
- [ ] Login/Register formları çalışıyor
- [ ] Alerts real-time polling çalışıyor
- [ ] Alert acknowledge çalışıyor
- [ ] Logout çalışıyor
- [ ] Protected routes çalışıyor

---

## 🔒 Security Checklist

### JWT Token
- [ ] Token 24 saat sonra süresi dolur
- [ ] Token refresh mechanism yok (yeniden login gerek)
- [ ] Token localStorage'da saklanır

### Password
- [ ] Şifreler bcrypt ile hash'leniyor
- [ ] Min 8 character (enforce et)
- [ ] Salt rounds: 10

### HTTPS (Production)
- [ ] HTTPS kullan (HTTP değil)
- [ ] CORS properly configured
- [ ] CSRF protection (if needed)

---

## 📈 Performance Checklist

### Backend
- [ ] Response time < 200ms (normal case)
- [ ] Database queries optimized
- [ ] Redis caching aktif
- [ ] Connection pooling aktif

### Frontend
- [ ] Bundle size < 500KB
- [ ] LCP (Largest Contentful Paint) < 2.5s
- [ ] FID (First Input Delay) < 100ms
- [ ] CLS (Cumulative Layout Shift) < 0.1

---

## 🚢 Deployment Checklist (Production)

- [ ] Environment variables güvenli depolanmış
- [ ] Database backups configured
- [ ] Redis persistence enabled
- [ ] SSL/HTTPS certificates installed
- [ ] Firewall rules configured
- [ ] Rate limiting enabled
- [ ] Monitoring/Alerting setup
- [ ] Logging centralized
- [ ] CDN configured (if applicable)

---

## 📞 Support

Sorunlarınız varsa:
1. SETUP_GUIDE.md kontrol et
2. API_DOCUMENTATION.md kontrol et
3. GitHub Issues aç
4. Docker logs kontrol et: `docker-compose logs`

---

## ✨ Quick Tips

### Logs Okumak
```bash
# Tüm services
docker-compose logs -f

# Spesifik service
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f database

# Son 100 line
docker-compose logs --tail=100
```

### Database İçeriğini Kontrol Etmek
```bash
docker-compose exec database psql -U postgres -d smartpharma

# SQL komutlar:
SELECT * FROM public.user;
SELECT * FROM public.product;
SELECT * FROM public.alert;
```

### Redis Cache'i Temizlemek
```bash
docker-compose exec redis redis-cli

# Redis CLI'da:
FLUSHALL
DBSIZE
```

### Servisleri Yeniden Başlatmak
```bash
# Tek service
docker-compose restart backend

# Tümü
docker-compose restart
```

---

## 🎯 Başarılı Setup Göstergeleri

- [x] Docker servisleri çalışıyor
- [x] Frontend http://localhost:5173 erişilebilir
- [x] Backend http://localhost:8000 erişilebilir
- [x] Database migrations tamamlandı
- [x] Test'ler pass ediyor
- [x] API Docs http://localhost:8000/docs erişilebilir

---

**Her şey tamam görünüyor? Hoş geldiniz SmartPharma'ya! 🎉**

Sorularınız varsa: SETUP_GUIDE.md veya API_DOCUMENTATION.md'ye bakın.
