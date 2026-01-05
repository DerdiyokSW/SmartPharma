import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function Alerts() {
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('all');
  const navigate = useNavigate();
  const { user } = useAuth();

  useEffect(() => {
    fetchAlerts();
  }, []);

  const fetchAlerts = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/alerts', {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`
        }
      });
      if (response.ok) {
        const data = await response.json();
        setAlerts(data);
      }
    } catch (error) {
      console.error('Uyarılar alınamadı:', error);
    } finally {
      setLoading(false);
    }
  };

  const acknowledgeAlert = async (alertId) => {
    try {
      const response = await fetch(`http://localhost:8000/api/alerts/${alertId}/ack`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`
        }
      });
      if (response.ok) {
        fetchAlerts();
      }
    } catch (error) {
      console.error('Uyarı onaylanamadı:', error);
    }
  };

  // Uyarıları kategorilere ayır
  const criticalAlerts = alerts.filter(a => a.severity === 'high' && !a.acknowledged);
  const mediumAlerts = alerts.filter(a => a.severity === 'medium' && !a.acknowledged);
  const acknowledgedAlerts = alerts.filter(a => a.acknowledged);

  const getFilteredAlerts = () => {
    if (filter === 'critical') return criticalAlerts;
    if (filter === 'medium') return mediumAlerts;
    if (filter === 'acknowledged') return acknowledgedAlerts;
    return alerts.filter(a => !a.acknowledged); // 'all' = okunmamış tümü
  };

  const filteredAlerts = getFilteredAlerts();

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
                <h1 className="text-3xl font-bold text-gray-900">🚨 Stok Uyarıları</h1>
                <p className="text-sm text-gray-600">
                  {criticalAlerts.length} kritik, {mediumAlerts.length} orta seviye uyarı
                </p>
              </div>
            </div>
            <div className="text-right">
              <p className="text-sm font-medium text-gray-900">{user?.email}</p>
              <p className="text-xs text-gray-500">Aktif Kullanıcı</p>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-4 py-8 sm:px-6 lg:px-8">
        {/* Özet İstatistik Kartları */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
          <div className="bg-gradient-to-br from-red-500 to-red-600 rounded-xl shadow-lg p-6 text-white">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm opacity-90 mb-1">🔴 KRİTİK UYARILAR</p>
                <p className="text-4xl font-bold">{criticalAlerts.length}</p>
                <p className="text-xs opacity-75 mt-2">Acil sipariş gerekli!</p>
              </div>
              <div className="text-6xl opacity-20">⚠️</div>
            </div>
          </div>

          <div className="bg-gradient-to-br from-orange-500 to-orange-600 rounded-xl shadow-lg p-6 text-white">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm opacity-90 mb-1">🟠 ORTA SEVİYE</p>
                <p className="text-4xl font-bold">{mediumAlerts.length}</p>
                <p className="text-xs opacity-75 mt-2">Yakında sipariş gerekebilir</p>
              </div>
              <div className="text-6xl opacity-20">📦</div>
            </div>
          </div>

          <div className="bg-gradient-to-br from-green-500 to-green-600 rounded-xl shadow-lg p-6 text-white">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm opacity-90 mb-1">✅ ONAYLANANLAR</p>
                <p className="text-4xl font-bold">{acknowledgedAlerts.length}</p>
                <p className="text-xs opacity-75 mt-2">İşleme alınmış uyarılar</p>
              </div>
              <div className="text-6xl opacity-20">✓</div>
            </div>
          </div>
        </div>

        {/* Filtre Butonları */}
        <div className="mb-6 flex gap-3 flex-wrap">
          <button
            onClick={() => setFilter('all')}
            className={`px-6 py-3 rounded-xl font-semibold transition-all shadow-md ${
              filter === 'all' 
                ? 'bg-blue-600 text-white scale-105' 
                : 'bg-white text-gray-700 hover:bg-gray-50'
            }`}
          >
            📋 Tüm Aktifler ({criticalAlerts.length + mediumAlerts.length})
          </button>
          <button
            onClick={() => setFilter('critical')}
            className={`px-6 py-3 rounded-xl font-semibold transition-all shadow-md ${
              filter === 'critical' 
                ? 'bg-red-600 text-white scale-105' 
                : 'bg-white text-gray-700 hover:bg-gray-50'
            }`}
          >
            🔴 Kritik ({criticalAlerts.length})
          </button>
          <button
            onClick={() => setFilter('medium')}
            className={`px-6 py-3 rounded-xl font-semibold transition-all shadow-md ${
              filter === 'medium' 
                ? 'bg-orange-600 text-white scale-105' 
                : 'bg-white text-gray-700 hover:bg-gray-50'
            }`}
          >
            🟠 Orta Seviye ({mediumAlerts.length})
          </button>
          <button
            onClick={() => setFilter('acknowledged')}
            className={`px-6 py-3 rounded-xl font-semibold transition-all shadow-md ${
              filter === 'acknowledged' 
                ? 'bg-green-600 text-white scale-105' 
                : 'bg-white text-gray-700 hover:bg-gray-50'
            }`}
          >
            ✅ Onaylananlar ({acknowledgedAlerts.length})
          </button>
        </div>

        {/* Alert List */}
        {loading ? (
          <div className="text-center py-12">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-red-600 mx-auto"></div>
            <p className="mt-4 text-gray-600">Uyarılar yükleniyor...</p>
          </div>
        ) : (
          <div className="space-y-3">
            {filteredAlerts.map((alert) => (
              <div
                key={alert.id}
                className={`bg-white rounded-xl shadow-md hover:shadow-xl transition-all duration-200 p-5 border-l-8 ${
                  alert.severity === 'high' 
                    ? 'border-red-500' 
                    : alert.severity === 'medium' 
                    ? 'border-orange-500' 
                    : 'border-yellow-500'
                } ${alert.acknowledged ? 'opacity-60' : ''}`}
              >
                <div className="flex items-start gap-4">
                  {/* İkon ve Öncelik Badge */}
                  <div className="flex-shrink-0">
                    <div className={`w-16 h-16 rounded-full flex items-center justify-center text-3xl ${
                      alert.severity === 'high' 
                        ? 'bg-red-100' 
                        : alert.severity === 'medium' 
                        ? 'bg-orange-100' 
                        : 'bg-yellow-100'
                    }`}>
                      📦
                    </div>
                  </div>

                  {/* İçerik */}
                  <div className="flex-1">
                    <div className="flex items-start justify-between mb-2">
                      <div>
                        <h3 className="text-xl font-bold text-gray-900 mb-1">
                          {alert.payload?.product_name || `Ürün ID: ${alert.product_id}`}
                        </h3>
                        <div className="flex items-center gap-2">
                          <span className={`text-xs px-3 py-1 rounded-full font-bold ${
                            alert.severity === 'high' 
                              ? 'bg-red-200 text-red-900' 
                              : alert.severity === 'medium' 
                              ? 'bg-orange-200 text-orange-900' 
                              : 'bg-yellow-200 text-yellow-900'
                          }`}>
                            {alert.severity === 'high' ? '🔴 KRİTİK' : 
                             alert.severity === 'medium' ? '🟠 ORTA' : '🟡 DÜŞÜK'}
                          </span>
                          <span className="text-xs text-gray-500">
                            {new Date(alert.created_at).toLocaleDateString('tr-TR', { 
                              day: 'numeric', 
                              month: 'short', 
                              hour: '2-digit', 
                              minute: '2-digit' 
                            })}
                          </span>
                        </div>
                      </div>
                      
                      {/* Aksiyon Butonları */}
                      <div className="flex items-center gap-2">
                        {!alert.acknowledged ? (
                          <button
                            onClick={() => acknowledgeAlert(alert.id)}
                            className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition text-sm font-semibold shadow-md hover:shadow-lg"
                          >
                            ✓ İşleme Al
                          </button>
                        ) : (
                          <div className="px-4 py-2 bg-green-100 text-green-800 rounded-lg text-sm font-semibold">
                            ✓ İşleme Alındı
                          </div>
                        )}
                      </div>
                    </div>
                    
                    {/* Stok Bilgisi */}
                    <div className="bg-gray-50 rounded-lg p-4 mb-3">
                      <div className="grid grid-cols-2 gap-4">
                        <div>
                          <p className="text-xs text-gray-500 mb-1">Mevcut Stok</p>
                          <p className="text-2xl font-bold text-gray-900">
                            {alert.payload?.current_stock} <span className="text-sm text-gray-500">adet</span>
                          </p>
                        </div>
                        <div>
                          <p className="text-xs text-gray-500 mb-1">Eşik Değer</p>
                          <p className="text-2xl font-bold text-orange-600">
                            {alert.payload?.alert_threshold} <span className="text-sm text-gray-500">adet</span>
                          </p>
                        </div>
                      </div>
                      
                      {/* İlerleme Barı */}
                      <div className="mt-3">
                        <div className="h-2 bg-gray-200 rounded-full overflow-hidden">
                          <div 
                            className={`h-full transition-all ${
                              alert.severity === 'high' ? 'bg-red-500' : 'bg-orange-500'
                            }`}
                            style={{ 
                              width: `${Math.min(100, (alert.payload?.current_stock / alert.payload?.alert_threshold) * 100)}%` 
                            }}
                          />
                        </div>
                      </div>
                    </div>
                    
                    {/* Tavsiye */}
                    <div className={`rounded-lg p-3 ${
                      alert.severity === 'high' 
                        ? 'bg-red-50 border-l-4 border-red-500' 
                        : 'bg-orange-50 border-l-4 border-orange-500'
                    }`}>
                      <p className="text-sm font-medium text-gray-700">
                        💡 <strong>Tavsiye:</strong> {alert.payload?.message}
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}

        {!loading && filteredAlerts.length === 0 && (
          <div className="text-center py-16">
            <div className="text-6xl mb-4">✅</div>
            <p className="text-gray-600 text-xl font-semibold mb-2">Harika! Hiç uyarı yok</p>
            <p className="text-gray-500">Tüm stoklar yeterli seviyede</p>
          </div>
        )}
      </div>
    </div>
  );
}
