from datetime import datetime, timedelta, timezone
from typing import Dict
from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
import time

# Rate limiting için bellek içi cache
_rate_limit_cache: Dict[str, list] = {}


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Basit rate limiting middleware
    IP başına dakikada maksimum 60 istek
    """
    
    def __init__(self, app, max_requests: int = 60, window_seconds: int = 60):
        super().__init__(app)
        self.max_requests = max_requests
        self.window_seconds = window_seconds
    
    async def dispatch(self, request: Request, call_next):
        # Health check, docs ve OPTIONS request'leri için rate limit yok
        if request.url.path in ["/health", "/docs", "/openapi.json"] or request.method == "OPTIONS":
            return await call_next(request)
        
        client_ip = request.client.host
        current_time = time.time()
        
        # IP'nin istek geçmişini al
        if client_ip not in _rate_limit_cache:
            _rate_limit_cache[client_ip] = []
        
        # Eski istekleri temizle
        _rate_limit_cache[client_ip] = [
            req_time for req_time in _rate_limit_cache[client_ip]
            if current_time - req_time < self.window_seconds
        ]
        
        # Rate limit kontrolü
        if len(_rate_limit_cache[client_ip]) >= self.max_requests:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Çok fazla istek. Dakikada maksimum {self.max_requests} istek yapabilirsiniz."
            )
        
        # İsteği kaydet
        _rate_limit_cache[client_ip].append(current_time)
        
        # Periyodik cache temizliği (1000'den fazla IP varsa)
        if len(_rate_limit_cache) > 1000:
            self._cleanup_cache(current_time)
        
        response = await call_next(request)
        return response
    
    def _cleanup_cache(self, current_time: float):
        """Eski IP kayıtlarını temizle"""
        expired_ips = [
            ip for ip, times in _rate_limit_cache.items()
            if not times or (current_time - times[-1]) > self.window_seconds * 2
        ]
        for ip in expired_ips:
            del _rate_limit_cache[ip]
