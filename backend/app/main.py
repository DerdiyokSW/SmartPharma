# -*- coding: utf-8 -*-
"""SmartPharma Backend API - Ana uygulama dosyası"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
import logging

from app.routers import auth, products, stock, alerts, ai_summary, integrations, analytics, patients, prescriptions, admin, stock_changes
from app.core.config import settings
from app.core.rate_limit import RateLimitMiddleware

# Logging konfigurasyonu
logging.basicConfig(
    level=logging.INFO if not settings.DEBUG else logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="SmartPharma API",
    description="Eczane stok yönetim sistemi",
    version="1.0.0"
)

# CORS middleware - Güvenli konfigrasyon
allowed_origins = [
    "http://localhost:3000",
    "http://localhost:5173",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:5173",
]

# Production'da sadece belirli domain'lere izin ver
if settings.ENVIRONMENT == "production":
    allowed_origins = [
        "https://yourdomain.com",
        "https://www.yourdomain.com"
    ]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rate limiting middleware (dakikada 60 istek)
app.add_middleware(RateLimitMiddleware, max_requests=60, window_seconds=60)

# Router'ları /api prefix'i ile ekle
app.include_router(auth.router, prefix="/api/auth")
app.include_router(products.router, prefix="/api/products")
app.include_router(stock.router, prefix="/api/stock")
app.include_router(alerts.router, prefix="/api/alerts")
app.include_router(ai_summary.router, prefix="/api/ai")
app.include_router(integrations.router, prefix="/api/integrations")
app.include_router(analytics.router, prefix="/api/analytics")
app.include_router(patients.router, prefix="/api/patients")
app.include_router(prescriptions.router, prefix="/api/prescriptions")
app.include_router(admin.router, prefix="/api/admin")
app.include_router(stock_changes.router, prefix="/api/stock-changes")


# Global exception handlers
@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request, exc):
    logger.error(f"HTTP hatası: {exc.status_code} - {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    logger.error(f"Validasyon hatası: {exc}")
    return JSONResponse(
        status_code=422,
        content={"detail": "Geçersiz veri formatı", "errors": exc.errors()}
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    logger.exception(f"Beklenmeyen hata: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Sunucu hatası"}
    )

# Global exception handlers
@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request, exc):
    logger.error(f"HTTP hatası: {exc.status_code} - {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    logger.error(f"Validasyon hatası: {exc}")
    return JSONResponse(
        status_code=422,
        content={"detail": "Geçersiz veri formatı", "errors": exc.errors()}
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    logger.exception(f"Beklenmeyen hata: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Sunucu hatası"}
    )


@app.get("/health")
async def health_check():
    """Sağlık kontrol endpoint'i"""
    return {
        "status": "ok",
        "service": "SmartPharma API",
        "version": "1.0.0"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
