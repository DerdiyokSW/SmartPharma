import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function AIAnalysis() {
  const [loading, setLoading] = useState(false);
  const [analysisResult, setAnalysisResult] = useState(null);
  const navigate = useNavigate();
  const { user } = useAuth();

  const runAnalysis = async () => {
    setLoading(true);
    try {
      const response = await fetch('http://localhost:8000/api/ai/summary', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          question: "Eczanemin mevcut durumunu analiz et. Stok durumu, hasta profili ve genel öneriler ver."
        })
      });
      
      if (response.ok) {
        const data = await response.json();
        setAnalysisResult(data);
      }
    } catch (error) {
      console.error('AI analizi başarısız:', error);
      setAnalysisResult({ 
        summary: 'Analiz sırasında bir hata oluştu. Lütfen daha sonra tekrar deneyin.',
        error: true 
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50">
      {/* Header */}
      <div className="bg-white shadow-lg">
        <div className="max-w-7xl mx-auto px-4 py-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center">
            <div className="flex items-center gap-4">
              <button
                onClick={() => navigate('/')}
                className="text-gray-600 hover:text-gray-900 transition"
              >
                ← Geri
              </button>
              <div>
                <h1 className="text-3xl font-bold text-gray-900">📊 Yapay Zeka Analizi</h1>
                <p className="text-sm text-gray-600">Groq AI ile akıllı analiz</p>
              </div>
            </div>
            <div className="flex items-center gap-4">
              <button
                onClick={() => navigate('/analytics')}
                className="px-4 py-2 bg-gradient-to-r from-cyan-500 to-blue-600 text-white rounded-lg hover:shadow-lg transition font-medium text-sm"
              >
                📈 Grafik Analiz
              </button>
              <div className="text-right">
                <p className="text-sm font-medium text-gray-900">{user?.email}</p>
                <p className="text-xs text-gray-500">Aktif Kullanıcı</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-4xl mx-auto px-4 py-8 sm:px-6 lg:px-8">
        {/* Info Card */}
        <div className="bg-gradient-to-r from-orange-500 to-red-600 rounded-2xl shadow-xl p-8 mb-8 text-white">
          <h2 className="text-2xl font-bold mb-2">🤖 AI Destekli Analiz</h2>
          <p className="text-lg opacity-90 mb-4">
            Groq AI modelini kullanarak eczanenizin stok durumunu, hasta profilini ve satış trendlerini analiz edin.
          </p>
          <ul className="space-y-2 text-sm opacity-90">
            <li>✓ 2080 hasta verisi analizi</li>
            <li>✓ 201 ürün stok optimizasyonu</li>
            <li>✓ 2515 reçete trend analizi</li>
            <li>✓ Akıllı öneriler ve tahminler</li>
          </ul>
        </div>

        {/* Analysis Button */}
        <div className="text-center mb-8">
          <button
            onClick={runAnalysis}
            disabled={loading}
            className="px-8 py-4 bg-gradient-to-r from-orange-500 to-red-600 text-white rounded-xl font-bold text-lg hover:shadow-xl transition-all duration-300 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? '⏳ Analiz ediliyor...' : '🚀 Analizi Başlat'}
          </button>
        </div>

        {/* Analysis Result */}
        {analysisResult && (
          <div className={`bg-white rounded-xl shadow-xl p-8 ${analysisResult.error ? 'border-l-4 border-red-500' : 'border-l-4 border-green-500'}`}>
            <h3 className="text-xl font-bold text-gray-900 mb-4">
              {analysisResult.error ? '⚠️ Hata' : '✅ Analiz Sonucu'}
            </h3>
            <div className="prose prose-sm max-w-none">
              <p className="text-gray-700 leading-relaxed whitespace-pre-wrap">
                {analysisResult.summary}
              </p>
            </div>
            
            {analysisResult.metadata && (
              <div className="mt-6 pt-6 border-t border-gray-200">
                <h4 className="text-sm font-semibold text-gray-700 mb-2">Analiz Detayları:</h4>
                <div className="grid grid-cols-2 gap-4 text-sm text-gray-600">
                  <div>
                    <span className="font-medium">Model:</span> {analysisResult.metadata.model}
                  </div>
                  <div>
                    <span className="font-medium">Token Kullanımı:</span> {analysisResult.metadata.tokens_used}
                  </div>
                  <div>
                    <span className="font-medium">Süre:</span> {analysisResult.metadata.processing_time_ms}ms
                  </div>
                </div>
              </div>
            )}
          </div>
        )}

        {/* Feature Cards */}
        {!analysisResult && !loading && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mt-8">
            <div className="bg-white rounded-xl shadow-lg p-6">
              <div className="text-4xl mb-3">📈</div>
              <h3 className="text-lg font-bold text-gray-900 mb-2">Stok Tahminleri</h3>
              <p className="text-sm text-gray-600">
                Geçmiş satış verilerine dayanarak hangi ürünlerin ne zaman tükeneceğini öğrenin.
              </p>
            </div>
            
            <div className="bg-white rounded-xl shadow-lg p-6">
              <div className="text-4xl mb-3">🎯</div>
              <h3 className="text-lg font-bold text-gray-900 mb-2">Talep Analizi</h3>
              <p className="text-sm text-gray-600">
                Hasta profiline göre hangi ilaçlara daha fazla talep olduğunu keşfedin.
              </p>
            </div>
            
            <div className="bg-white rounded-xl shadow-lg p-6">
              <div className="text-4xl mb-3">💡</div>
              <h3 className="text-lg font-bold text-gray-900 mb-2">Akıllı Öneriler</h3>
              <p className="text-sm text-gray-600">
                Stok optimizasyonu ve satış artışı için yapay zeka önerileri alın.
              </p>
            </div>
            
            <div className="bg-white rounded-xl shadow-lg p-6">
              <div className="text-4xl mb-3">⚡</div>
              <h3 className="text-lg font-bold text-gray-900 mb-2">Hızlı Yanıt</h3>
              <p className="text-sm text-gray-600">
                Groq'un yüksek performanslı modelleri ile saniyeler içinde analiz.
              </p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
