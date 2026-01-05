import hashlib
import json
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta, timezone
import redis

from app.core.config import settings

# Redis baglantisini kurmayi dene; olmazsa bellek ici fallback kullan
try:
    redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)
    redis_client.ping()
    REDIS_AVAILABLE = True
except Exception:
    REDIS_AVAILABLE = False
    redis_client = None

# Bellek ici onbellek
_memory_cache: Dict[str, Dict[str, Any]] = {}


def generate_summary_mock(
    product_name: str,
    stock_history: List[int],
    trend_direction: Optional[str] = None
) -> str:
    """LLM kullanmadan ornek (mock) AI ozet uretir."""
    if not stock_history:
        return f"{product_name} icin stok gecmisi bulunmuyor."
    
    current = stock_history[-1] if stock_history else 0
    previous = stock_history[0] if len(stock_history) > 1 else current
    
    if trend_direction == "down":
        days_info = " Urun dusus trendinde, 3 gun sonra tukenecek gibi."
    elif trend_direction == "up":
        days_info = " Urun artis trendinde, stok yeterli gorunuyor."
    else:
        days_info = " Urun istikrarli, stok yonetimi normal seyrediyor."
    
    change_percent = ((current - previous) / max(abs(previous), 1)) * 100
    
    summary = f"{product_name} icin mevcut stok: {current} birim.{days_info}"
    
    if change_percent > 10:
        summary += " Son donemde stok artisi var."
    elif change_percent < -10:
        summary += " Son donemde stok azalisi hizlanmis."
    
    return summary


def generate_summary_llm(
    product_name: str,
    stock_history: List[int],
    trend_direction: Optional[str] = None,
    weekly_change: Optional[float] = None
) -> Optional[str]:
    """Groq AI kullanarak özet üret (anahtar yoksa mock'a düşer)."""
    if not settings.GROQ_API_KEY:
        return generate_summary_mock(product_name, stock_history, trend_direction)
    
    try:
        from groq import Groq
        
        client = Groq(
            api_key=settings.GROQ_API_KEY
        )
        
        current_stock = stock_history[-1] if stock_history else 0
        history_str = ", ".join(map(str, stock_history[-7:]))  # Son 7 değer
        
        prompt = f"""
Eczane ilaç stok yönetimi için kısa bir özet oluştur:

İlaç Adı: {product_name}
Mevcut Stok: {current_stock} birim
Son 7 Günün Stok Bilgisi: {history_str}
Trend: {trend_direction or 'bilinmiyor'}
Haftalık Değişim: {weekly_change or 'hesaplanmadı'}%

100 karakteri geçmeyen özet. Türkçe. Operasyonel tavsiye ver.
"""
        
        response = client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "Sen eczane stok yönetimi uzmanısın. Kısa, öz ve pratik tavsiyelerde bulunursun."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.7,
            max_tokens=150
        )
        
        summary = response.choices[0].message.content.strip()
        return summary
        
    except Exception as e:
        # Hata durumunda mock'a düş
        return generate_summary_mock(product_name, stock_history, trend_direction)


def get_summary_cached(
    product_name: str,
    stock_history: List[int],
    trend_direction: Optional[str] = None,
    weekly_change: Optional[float] = None,
    use_llm: bool = False
) -> str:
    """Onbellekli AI ozetini getir."""
    
    # Cache anahtari olustur
    history_str = ",".join(map(str, stock_history))
    payload = f"{product_name}:{history_str}:{trend_direction}:{weekly_change}"
    cache_key = f"summary:{hashlib.sha1(payload.encode()).hexdigest()}"
    
    # Redis cache kontrolu
    if REDIS_AVAILABLE and redis_client:
        try:
            cached = redis_client.get(cache_key)
            if cached:
                return cached
        except Exception:
            pass
    
    # Bellek cache kontrolu
    if cache_key in _memory_cache:
        cached_data = _memory_cache[cache_key]
        if cached_data.get("expires_at", 0) > datetime.now(timezone.utc).timestamp():
            return cached_data.get("summary", "")
    
    # Ozet uret
    if use_llm:
        summary = generate_summary_llm(product_name, stock_history, trend_direction, weekly_change)
    else:
        summary = generate_summary_mock(product_name, stock_history, trend_direction)
    
    if not summary:
        summary = generate_summary_mock(product_name, stock_history, trend_direction)
    
    # 1 saatlik cache
    ttl_seconds = 3600
    cache_data = {
        "summary": summary,
        "expires_at": (datetime.now(timezone.utc) + timedelta(seconds=ttl_seconds)).timestamp()
    }
    
    if REDIS_AVAILABLE and redis_client:
        try:
            redis_client.setex(cache_key, ttl_seconds, summary)
        except Exception:
            _memory_cache[cache_key] = cache_data
    else:
        _memory_cache[cache_key] = cache_data
    
    return summary


def generate_ai_analysis(
    question: str,
    stats: dict,
    db
) -> str:
    """Genel eczane analizi için AI özeti üret"""
    
    if not settings.GROQ_API_KEY:
        return f"""
📊 Eczane Durum Özeti

Toplam Hasta: {stats['patients']}
Toplam Ürün: {stats['products']}
Toplam Reçete: {stats['prescriptions']}
Kritik Stok: {stats['critical_products']} ürün

{question}

💡 AI analizi için GROQ_API_KEY ayarlanmalı. Şu an temel istatistikler görüntüleniyor.
"""
    
    try:
        from groq import Groq
        from sqlalchemy import text
        
        client = Groq(
            api_key=settings.GROQ_API_KEY
        )
        
        # En kritik ürünleri al
        critical_products_query = text("""
            SELECT p.name, p.category, sr.quantity, p.alert_threshold
            FROM products p
            LEFT JOIN LATERAL (
                SELECT quantity 
                FROM stock_records 
                WHERE product_id = p.id 
                ORDER BY timestamp DESC 
                LIMIT 1
            ) sr ON true
            WHERE sr.quantity <= p.alert_threshold
            ORDER BY (sr.quantity::float / NULLIF(p.alert_threshold, 1)) ASC
            LIMIT 10
        """)
        critical_products = db.execute(critical_products_query).fetchall()
        
        # Son 7 günün reçete trendi
        trend_query = text("""
            SELECT DATE(prescription_date), COUNT(*) 
            FROM prescriptions 
            WHERE prescription_date >= CURRENT_DATE - INTERVAL '7 days'
            GROUP BY DATE(prescription_date) 
            ORDER BY DATE(prescription_date)
        """)
        prescription_trend = db.execute(trend_query).fetchall()
        
        # En çok reçete edilen ilaçlar
        top_products_query = text("""
            SELECT p.name, p.category, COUNT(*) as prescription_count
            FROM prescription_items pi
            JOIN products p ON pi.product_id = p.id
            JOIN prescriptions pr ON pi.prescription_id = pr.id
            WHERE pr.prescription_date >= CURRENT_DATE - INTERVAL '30 days'
            GROUP BY p.id, p.name, p.category
            ORDER BY prescription_count DESC
            LIMIT 10
        """)
        top_products = db.execute(top_products_query).fetchall()
        
        # STOK DEĞİŞİM ANALİZİ (SON 7 GÜN)
        stock_changes_query = text("""
            WITH stock_changes AS (
                SELECT 
                    p.name,
                    p.category,
                    sr.quantity as new_quantity,
                    LAG(sr.quantity) OVER (PARTITION BY sr.product_id ORDER BY sr.timestamp) as old_quantity,
                    sr.timestamp,
                    sr.source
                FROM stock_records sr
                JOIN products p ON sr.product_id = p.id
                WHERE sr.timestamp >= CURRENT_DATE - INTERVAL '7 days'
            )
            SELECT 
                name,
                category,
                SUM(new_quantity - COALESCE(old_quantity, new_quantity)) as total_change,
                COUNT(*) as change_count,
                source
            FROM stock_changes
            WHERE old_quantity IS NOT NULL
            GROUP BY name, category, source
            HAVING SUM(new_quantity - COALESCE(old_quantity, new_quantity)) != 0
            ORDER BY ABS(SUM(new_quantity - COALESCE(old_quantity, new_quantity))) DESC
            LIMIT 10
        """)
        stock_changes = db.execute(stock_changes_query).fetchall()
        
        # Detaylı prompt oluştur
        critical_list = "\\n".join([f"  • {p[0]} ({p[1]}): {p[2]} kutu kaldı (Eşik: {p[3]})" for p in critical_products[:5]])
        trend_list = "\\n".join([f"  • {t[0]}: {t[1]} reçete" for t in prescription_trend])
        top_list = "\\n".join([f"  • {p[0]} ({p[1]}): {p[2]} kez reçete edildi" for p in top_products[:5]])
        
        # Stok değişim bilgisi
        if stock_changes:
            change_list = "\\n".join([
                f"  • {c[0]} ({c[1]}): {c[2]:+d} birim değişim ({c[3]} kez, kaynak: {c[4]})" 
                for c in stock_changes[:8]
            ])
        else:
            change_list = "  • Son 7 günde stok değişimi kaydı yok"
        
        prompt = f"""
Eczane yönetim sistemi için DETAYLI ve UYGULANABILIR analiz yap:

📊 GENEL İSTATİSTİKLER:
- Toplam Hasta: {stats['patients']}
- Toplam Ürün: {stats['products']}
- Toplam Reçete: {stats['prescriptions']}
- Kritik Stokta Ürün: {stats['critical_products']}

🚨 EN KRİTİK STOKLAR (ACİL SIPARIŞ):
{critical_list}

📈 SON 7 GÜN REÇETE TRENDİ:
{trend_list}

💊 EN ÇOK REÇETE EDİLEN İLAÇLAR (Son 30 gün):
{top_list}

📉 STOK DEĞİŞİMLERİ (Son 7 gün):
{change_list}

KULLANICI SORUSU: {question}

LÜTFEN ŞU BAŞLIKLARDA DETAYLI ANALİZ VER:

1. 🎯 ACİL AKSİYON PLANI:
   - Hangi ilaçları bugün sipariş etmeliyim? (spesifik isimler ve önerilen miktarlar)
   - Kritik stoklar için öncelik sırası
   - Stok değişim hızına göre risk analizi

2. 📊 TREND ANALİZİ:
   - Reçete trendi artıyor mu azalıyor mu?
   - Hangi kategorilerde talep artışı var?
   - Stok değişim hızları normal mi?
   - Mevsimsel veya dönemsel öneriler

3. 💰 MALİYET OPTİMİZASYONU:
   - Fazla stok riski olan ürünler var mı?
   - Hangi ürünlerde stok dengelemesi yapılmalı?
   - Hızlı tükenen ürünlerde toplu sipariş fırsatı

4. 🔮 GELECEKTEKİ TAHMİNLER:
   - Önümüzdeki hafta için stok tahmini
   - Olası tükenme riskleri
   - Stok değişim hızına göre kaç gün dayanır?

5. ✅ DOĞRUDAN TAVSİYELER:
   - Eczacıya özel öneriler (hasta profili, stok stratejisi)
   - Uygulama adımları (bugün yap, bu hafta yap, bu ay yap)
   - Stok takibi için dikkat edilmesi gerekenler

Maksimum 500 kelime. Türkçe. Sayısal veriler ver. Spesifik ilaç isimleri kullan. Uygulanabilir olsun.
Stok değişimlerini analiz ederek gerçekçi öneriler sun.
"""
        
        response = client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "Sen deneyimli bir eczane yöneticisi ve stok optimizasyon uzmanısın. Verilere dayalı, spesifik ve uygulanabilir öneriler verirsin. Sayısal hedefler belirlersin. Eczacının bugün ne yapması gerektiğini net bir şekilde söylersin."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.7,
            max_tokens=1000
        )
        
        return response.choices[0].message.content.strip()
        
    except Exception as e:
        return f"""
📊 Eczane Durum Özeti

Toplam Hasta: {stats['patients']}
Toplam Ürün: {stats['products']}
Toplam Reçete: {stats['prescriptions']}
Kritik Stok: {stats['critical_products']} ürün

⚠️ AI analizi sırasında hata oluştu: {str(e)}

Sistem çalışıyor ancak detaylı AI analizi için GROQ_API_KEY kontrol edilmeli.
"""

