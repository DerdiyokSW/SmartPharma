import hmac
import hashlib
import json
from typing import Optional, Dict, Any
from datetime import datetime, timedelta, timezone
import httpx
import asyncio

from app.core.config import settings


async def send_webhook(
    url: str,
    event: str,
    payload: Dict[str, Any],
    secret: str,
    max_retries: int = 3
) -> bool:
    """HMAC-SHA256 imzalı webhook gönder (yeniden deneme destekli)"""
    
    # İmza oluştur
    payload_json = json.dumps(payload, sort_keys=True, default=str)
    signature = hmac.new(
        secret.encode(),
        payload_json.encode(),
        hashlib.sha256
    ).hexdigest()
    
    headers = {
        "Content-Type": "application/json",
        "X-Webhook-Signature": f"sha256={signature}",
        "X-Webhook-Event": event,
        "X-Webhook-Timestamp": datetime.now(timezone.utc).isoformat()
    }
    
    # Üstel gecikmeli yeniden deneme listesi
    retry_delays = [60, 300, 900]  # 1 dk, 5 dk, 15 dk
    
    async with httpx.AsyncClient(timeout=10.0) as client:
        for attempt in range(max_retries):
            try:
                response = await client.post(
                    url,
                    json=payload,
                    headers=headers
                )
                
                if response.status_code in [200, 201, 202]:
                    return True
                
            except Exception as e:
                if attempt < max_retries - 1:
                    delay = retry_delays[attempt]
                    await asyncio.sleep(delay)
                else:
                    return False
    
    return False


def verify_webhook_signature(
    payload: str,
    signature: str,
    secret: str
) -> bool:
    """Webhook imzasını doğrula"""
    expected_signature = hmac.new(
        secret.encode(),
        payload.encode(),
        hashlib.sha256
    ).hexdigest()
    
    # Remove 'sha256=' prefix if present
    if signature.startswith("sha256="):
        signature = signature[7:]
    
    return hmac.compare_digest(signature, expected_signature)
