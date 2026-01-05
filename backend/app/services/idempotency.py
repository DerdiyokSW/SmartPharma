import hashlib
import json
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any
import redis

from app.core.config import settings

# Redis bağlantısı kurmayı dene, olmazsa belleğe geri dön
try:
    redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)
    redis_client.ping()
    REDIS_AVAILABLE = True
except Exception:
    REDIS_AVAILABLE = False
    redis_client = None

# Bellek içi yedek önbellek
_memory_cache: Dict[str, Dict[str, Any]] = {}


def _cleanup_expired_memory_cache():
    """Bellek önbellleğindeki süresi dolmuş kayıtları temizle"""
    current_time = datetime.now(timezone.utc)
    expired_keys = []
    
    for key, data in _memory_cache.items():
        if 'timestamp' in data:
            timestamp = datetime.fromisoformat(data['timestamp'])
            if (current_time - timestamp).total_seconds() > 24 * 3600:
                expired_keys.append(key)
    
    for key in expired_keys:
        del _memory_cache[key]


def hash_request(data: Any) -> str:
    """İstek verisini hash'le"""
    json_str = json.dumps(data, sort_keys=True, default=str)
    return hashlib.sha256(json_str.encode()).hexdigest()


def save_idempotent_request(key: str, request_hash: str, response: Any) -> None:
    """Idempotent isteği ve yanıtını sakla"""
    # Periyodik temizlik
    if len(_memory_cache) > 100:  # 100'den fazla kayıt varsa temizle
        _cleanup_expired_memory_cache()
    
    ttl_seconds = 24 * 3600  # 24 saat
    
    request_data = {
        "request_hash": request_hash,
        "response": json.dumps(response, default=str),
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
    
    if REDIS_AVAILABLE and redis_client:
        try:
            redis_client.setex(
                f"idempotency:{key}",
                ttl_seconds,
                json.dumps(request_data)
            )
        except Exception:
            # Fallback to memory
            _memory_cache[key] = request_data
    else:
        _memory_cache[key] = request_data


def get_cached_response(key: str, request_hash: str) -> Optional[Any]:
    """Idempotent istek için önbellekten yanıt al"""
    
    if REDIS_AVAILABLE and redis_client:
        try:
            cached = redis_client.get(f"idempotency:{key}")
            if cached:
                data = json.loads(cached)
                if data.get("request_hash") == request_hash:
                    return json.loads(data.get("response", "{}"))
        except Exception:
            pass
    
    # Bellek önbellleğini kontrol et
    if key in _memory_cache:
        data = _memory_cache[key]
        if data.get("request_hash") == request_hash:
            return json.loads(data.get("response", "{}"))
    
    return None


def clear_idempotent_key(key: str) -> None:
    """Idempotent anahtarı önbellekten temizle"""
    if REDIS_AVAILABLE and redis_client:
        try:
            redis_client.delete(f"idempotency:{key}")
        except Exception:
            pass
    
    if key in _memory_cache:
        del _memory_cache[key]
