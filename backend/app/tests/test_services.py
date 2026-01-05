# -*- coding: utf-8 -*-
"""
SmartPharma Test Suite - Webhook ve AI Servisleri için Testler
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from app.services.webhook_dispatcher import dispatch_webhook
from app.services.ai_service import generate_summary_mock, generate_summary_llm


class TestWebhookDispatcher:
    """Webhook dispatcher test sınıfı"""
    
    @patch('app.services.webhook_dispatcher.httpx.post')
    def test_dispatch_webhook_success(self, mock_post):
        """Başarılı webhook gönderimi testi"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_post.return_value = mock_response
        
        result = dispatch_webhook(
            url="https://example.com/webhook",
            event_type="alert.created",
            payload={"alert_id": 1},
            secret="test_secret"
        )
        
        assert result is True
        mock_post.assert_called_once()
    
    @patch('app.services.webhook_dispatcher.httpx.post')
    def test_dispatch_webhook_failure(self, mock_post):
        """Başarısız webhook gönderimi testi"""
        mock_post.side_effect = Exception("Connection error")
        
        result = dispatch_webhook(
            url="https://example.com/webhook",
            event_type="alert.created",
            payload={"alert_id": 1},
            secret="test_secret"
        )
        
        assert result is False


class TestAIService:
    """AI servisi test sınıfı"""
    
    def test_generate_summary_mock(self):
        """Mock AI özet oluşturma testi"""
        summary = generate_summary_mock(
            product_name="Aspirin",
            stock_history=[100, 90, 80, 70],
            trend_direction="down"
        )
        
        assert "Aspirin" in summary
        assert "70 birim" in summary
        assert len(summary) > 0
    
    def test_generate_summary_mock_empty_history(self):
        """Boş stok geçmişi ile mock özet testi"""
        summary = generate_summary_mock(
            product_name="Paracetamol",
            stock_history=[],
            trend_direction=None
        )
        
        assert "Paracetamol" in summary
        assert "bulunmuyor" in summary
    
    @patch('app.services.ai_service.OpenAI')
    def test_generate_summary_llm_no_api_key(self, mock_openai):
        """API key olmadan LLM özet testi (mock'a düşmeli)"""
        with patch('app.services.ai_service.settings.OPENAI_API_KEY', ''):
            summary = generate_summary_llm(
                product_name="Aspirin",
                stock_history=[100, 90, 80],
                trend_direction="down",
                weekly_change=-20.0
            )
            
            assert "Aspirin" in summary
            assert len(summary) > 0
            mock_openai.assert_not_called()


class TestIdempotency:
    """Idempotency servisi için ek testler"""
    
    def test_memory_cache_cleanup(self):
        """Bellek cache temizleme testi"""
        from app.services.idempotency import _cleanup_expired_memory_cache, _memory_cache
        from datetime import datetime, timedelta, timezone
        
        # Eski tarihli veri ekle
        old_timestamp = (datetime.now(timezone.utc) - timedelta(days=2)).isoformat()
        _memory_cache['old_key'] = {
            'request_hash': 'abc123',
            'response': '{}',
            'timestamp': old_timestamp
        }
        
        # Yeni tarihli veri ekle
        new_timestamp = datetime.now(timezone.utc).isoformat()
        _memory_cache['new_key'] = {
            'request_hash': 'def456',
            'response': '{}',
            'timestamp': new_timestamp
        }
        
        # Temizleme
        _cleanup_expired_memory_cache()
        
        # Eski veri silinmeli, yeni veri kalmalı
        assert 'old_key' not in _memory_cache
        assert 'new_key' in _memory_cache
        
        # Temizle
        _memory_cache.clear()


class TestRateLimiting:
    """Rate limiting middleware testleri"""
    
    @pytest.mark.asyncio
    async def test_rate_limit_not_exceeded(self):
        """Rate limit aşılmadığında başarılı istek testi"""
        from app.core.rate_limit import RateLimitMiddleware
        from fastapi import Request
        from starlette.responses import Response
        
        async def dummy_call_next(request):
            return Response(content="OK", status_code=200)
        
        middleware = RateLimitMiddleware(None, max_requests=5, window_seconds=60)
        
        # Mock request
        request = Mock(spec=Request)
        request.url.path = "/test"
        request.client.host = "127.0.0.1"
        
        # İlk istek başarılı olmalı
        response = await middleware.dispatch(request, dummy_call_next)
        assert response.status_code == 200


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
