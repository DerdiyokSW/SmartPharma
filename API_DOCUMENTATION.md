# SmartPharma API Dokumentasyon

## API Base URL
- **Geliştirme:** `http://localhost:8000`
- **Üretim:** `https://api.smartpharma.com` (değişebilir)

## Authentication

Tüm endpoints (giriş/kayıt hariç) JWT Bearer token gerektirir:

```
Authorization: Bearer <token>
```

Token alma:
1. `/auth/register` veya `/auth/login` ile token al
2. Response'daki `access_token` alanını kullan
3. Tüm isteklerde header'a ekle

---

## Authentication Endpoints

### 1. Register (Kayıt)
```
POST /auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword123"
}
```

**Response (200):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "is_active": true,
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer"
}
```

**Errors:**
- `400`: Email zaten kayıtlı
- `422`: Geçersiz email formatı

---

### 2. Login (Giriş)
```
POST /auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword123"
}
```

**Response (200):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "is_active": true,
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer"
}
```

**Errors:**
- `401`: Geçersiz email veya şifre

---

### 3. Get Current User
```
GET /auth/me
Authorization: Bearer <token>
```

**Response (200):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "is_active": true
}
```

**Errors:**
- `403`: Token geçersiz veya süresi dolmuş

---

## Product Endpoints

### 1. Create Product
```
POST /products
Authorization: Bearer <token>
Content-Type: application/json

{
  "barcode": "1234567890123",
  "name": "Paracetamol 500mg",
  "category": "Pain Relief",
  "unit_price": 15.50,
  "alert_threshold": 10
}
```

**Response (200):**
```json
{
  "id": 1,
  "barcode": "1234567890123",
  "name": "Paracetamol 500mg",
  "category": "Pain Relief",
  "unit_price": 15.50,
  "alert_threshold": 10
}
```

**Errors:**
- `400`: Barcode zaten var
- `422`: Geçersiz veri

---

### 2. List Products
```
GET /products?skip=0&limit=20
Authorization: Bearer <token>
```

**Response (200):**
```json
[
  {
    "id": 1,
    "barcode": "1234567890123",
    "name": "Paracetamol 500mg",
    "category": "Pain Relief",
    "unit_price": 15.50,
    "alert_threshold": 10
  }
]
```

---

### 3. Get Product by Barcode
```
GET /products/{barcode}
Authorization: Bearer <token>
```

**Response (200):**
```json
{
  "id": 1,
  "barcode": "1234567890123",
  "name": "Paracetamol 500mg",
  "category": "Pain Relief",
  "unit_price": 15.50,
  "alert_threshold": 10
}
```

**Errors:**
- `404`: Ürün bulunamadı

---

### 4. Update Product
```
PUT /products/{barcode}
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "Paracetamol 500mg",
  "category": "Pain Relief",
  "unit_price": 16.00,
  "alert_threshold": 5
}
```

**Response (200):** Güncellenmiş ürün

**Errors:**
- `404`: Ürün bulunamadı

---

### 5. Delete Product
```
DELETE /products/{barcode}
Authorization: Bearer <token>
```

**Response (200):**
```json
{
  "message": "Product deleted successfully"
}
```

---

## Stock Endpoints

### 1. Update Stock (Stok Güncelleme)
```
POST /stock/update
Authorization: Bearer <token>
Content-Type: application/json
Idempotency-Key: 550e8400-e29b-41d4-a716-446655440000 (opsiyonel)

{
  "product_barcode": "1234567890123",
  "quantity": 50,
  "source": "purchase"
}
```

**Query Parameters:**
- `pharmacy_id` (opsiyonel): Eczane ID

**Headers:**
- `Idempotency-Key` (opsiyonel): Aynı istek tekrar edilirse aynı response döner

**Response (200):**
```json
{
  "id": 1,
  "product_barcode": "1234567890123",
  "quantity": 50,
  "source": "purchase",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

**Errors:**
- `404`: Ürün bulunamadı
- `400`: Geçersiz veri

---

### 2. Get Stock Status
```
GET /stock/{barcode}
Authorization: Bearer <token>
```

**Response (200):**
```json
{
  "product_barcode": "1234567890123",
  "total_quantity": 150,
  "last_updated": "2024-01-15T10:30:00Z",
  "recent_records": [
    {
      "id": 5,
      "quantity": 50,
      "source": "sales",
      "timestamp": "2024-01-15T10:30:00Z"
    },
    {
      "id": 4,
      "quantity": 100,
      "source": "purchase",
      "timestamp": "2024-01-15T09:00:00Z"
    }
  ]
}
```

---

## Alert Endpoints

### 1. List Alerts
```
GET /alerts?active_only=true&severity=high&alert_type=low_stock&pharmacy_id=1
Authorization: Bearer <token>
```

**Query Parameters:**
- `active_only` (boolean): Sadece aktif uyarıları getir
- `severity` (string): critical, high, medium, low
- `alert_type` (string): low_stock, expiry_soon, vb.
- `pharmacy_id` (integer): Eczane ID

**Response (200):**
```json
[
  {
    "id": 1,
    "product_id": 1,
    "product_name": "Paracetamol 500mg",
    "pharmacy_id": 1,
    "alert_type": "low_stock",
    "severity": "high",
    "payload": {
      "current": 5,
      "threshold": 10
    },
    "is_active": true,
    "acknowledged": false,
    "created_at": "2024-01-15T10:00:00Z",
    "updated_at": "2024-01-15T10:00:00Z"
  }
]
```

---

### 2. Get Alert Details
```
GET /alerts/{alert_id}
Authorization: Bearer <token>
```

**Response (200):** Alert objesi

**Errors:**
- `404`: Uyarı bulunamadı

---

### 3. Acknowledge Alert
```
POST /alerts/{alert_id}/ack
Authorization: Bearer <token>
```

**Response (200):**
```json
{
  "id": 1,
  "acknowledged": true,
  "acknowledged_at": "2024-01-15T10:30:00Z"
}
```

---

## AI/Summary Endpoints

### 1. Generate Summary
```
POST /ai/summary
Authorization: Bearer <token>
Content-Type: application/json

{
  "product_barcode": "1234567890123",
  "use_llm": false
}
```

**Parameters:**
- `product_barcode`: Ürün barcode'u
- `use_llm` (boolean): 
  - `false`: Mock türkçe özet (hızlı)
  - `true`: OpenAI ile gerçek özet (yavaş, API key gerekli)

**Response (200):**
```json
{
  "product_barcode": "1234567890123",
  "product_name": "Paracetamol 500mg",
  "summary": "Bu üründe son iki haftada %15 oranında satış artışı gözlemleniyor...",
  "trend": {
    "direction": "increasing",
    "weekly_change": 15.5,
    "predicted_stockout_days": 45
  },
  "cached": false,
  "generated_at": "2024-01-15T10:30:00Z"
}
```

**Errors:**
- `404`: Ürün bulunamadı
- `503`: OpenAI API hatası (use_llm=true)

---

## Integration/Webhook Endpoints

### 1. Register Webhook
```
POST /integrations/webhook
Authorization: Bearer <token>
Content-Type: application/json

{
  "url": "https://your-system.com/callback",
  "event_type": "alert_triggered",
  "secret": "your-webhook-secret"
}
```

**Response (200):**
```json
{
  "id": 1,
  "url": "https://your-system.com/callback",
  "event_type": "alert_triggered",
  "is_active": true,
  "created_at": "2024-01-15T10:00:00Z"
}
```

---

### 2. List Webhooks
```
GET /integrations/webhooks
Authorization: Bearer <token>
```

**Response (200):** Webhook listesi

---

### 3. Delete Webhook
```
DELETE /integrations/webhook/{webhook_id}
Authorization: Bearer <token>
```

**Response (200):**
```json
{
  "message": "Webhook deleted"
}
```

---

### 4. Webhook Callback (İçeri)
SmartPharma webhook'ları HMAC-SHA256 imzası ile gönderir:

```
POST https://your-system.com/callback
Content-Type: application/json
X-SmartPharma-Signature: sha256=<hmac-signature>

{
  "event": "alert_triggered",
  "data": {
    "alert_id": 1,
    "product_barcode": "1234567890123",
    "alert_type": "low_stock",
    "severity": "high"
  },
  "timestamp": "2024-01-15T10:30:00Z"
}
```

**İmzayı doğrula:**
```python
import hmac
import hashlib

secret = "your-webhook-secret"
body = request.body  # Raw body
signature = request.headers.get("X-SmartPharma-Signature")
expected = "sha256=" + hmac.new(
    secret.encode(),
    body,
    hashlib.sha256
).hexdigest()

if signature == expected:
    # Webhook geçerli
    pass
```

---

## Health Check

### 1. API Health
```
GET /health
```

**Response (200):**
```json
{
  "status": "ok",
  "database": "connected",
  "redis": "connected",
  "version": "1.0.0"
}
```

---

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Açıklamayı hatanın nedeni"
}
```

### 401 Unauthorized
```json
{
  "detail": "Invalid credentials"
}
```

### 403 Forbidden
```json
{
  "detail": "Not authenticated"
}
```

### 404 Not Found
```json
{
  "detail": "Resource not found"
}
```

### 422 Unprocessable Entity
```json
{
  "detail": [
    {
      "loc": ["body", "field_name"],
      "msg": "Hata açıklaması",
      "type": "value_error"
    }
  ]
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```

---

## Rate Limiting

Şu anda rate limiting yok, fakat üretimde eklenebilir.

---

## API Swagger Docs

Etkileşimli API dokümantasyonu:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

---

## Örnek Workflow

### 1. Kayıt Ol
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "securepassword123"
  }'
```

### 2. Ürün Ekle
```bash
TOKEN="<access_token buraya>"
curl -X POST http://localhost:8000/products \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "barcode": "1234567890123",
    "name": "Paracetamol 500mg",
    "category": "Pain Relief",
    "unit_price": 15.50,
    "alert_threshold": 10
  }'
```

### 3. Stok Güncelle
```bash
curl -X POST http://localhost:8000/stock/update \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: 550e8400-e29b-41d4-a716-446655440000" \
  -d '{
    "product_barcode": "1234567890123",
    "quantity": 50,
    "source": "purchase"
  }'
```

### 4. Uyarıları Getir
```bash
curl -X GET http://localhost:8000/alerts?active_only=true \
  -H "Authorization: Bearer $TOKEN"
```

---

## Best Practices

1. **Token Saklama:** Token'ı güvenli localStorage veya session storage'da sakla
2. **Token Yenileme:** Token süresi dolunca yeniden login yap
3. **Error Handling:** Tüm error response'larını handle et
4. **Idempotency:** Tekrar edilebilir işlemler için Idempotency-Key kullan
5. **Caching:** Trend ve özet verilerini client'de cache'le
6. **Webhook Verification:** Webhook'ları HMAC imza ile doğrula

---

## Versioning

API version'u URL'ye eklenmez. Backward compatibility sağlanır. Major breaking changes için yeni endpoint'ler oluşturulur.

---

## İletişim

API hataları veya sorularınız için GitHub issues açın.
