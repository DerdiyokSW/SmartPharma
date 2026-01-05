import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function Dashboard() {
  const [stats, setStats] = useState({
    patients: 0,
    prescriptions: 0,
    products: 0,
    alerts: 0
  });
  const [loading, setLoading] = useState(false);
  const [batchResult, setBatchResult] = useState(null);
  const navigate = useNavigate();
  const { user, logout } = useAuth();

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      const token = localStorage.getItem('token');
      const headers = { 'Authorization': `Bearer ${token}` };

      // Tüm istatistikleri paralel olarak çek
      const [patientsRes, prescriptionsRes, productsRes, alertsRes] = await Promise.all([
        fetch('http://localhost:8000/api/patients?limit=10000', { headers }),
        fetch('http://localhost:8000/api/prescriptions?limit=10000', { headers }),
        fetch('http://localhost:8000/api/products?limit=10000', { headers }),
        fetch('http://localhost:8000/api/alerts', { headers })
      ]);

      const patients = patientsRes.ok ? await patientsRes.json() : [];
      const prescriptions = prescriptionsRes.ok ? await prescriptionsRes.json() : [];
      const products = productsRes.ok ? await productsRes.json() : [];
      const alerts = alertsRes.ok ? await alertsRes.json() : [];

      setStats({
        patients: patients.length,
        prescriptions: prescriptions.length,
        products: products.length,
        alerts: alerts.length
      });
    } catch (error) {
      console.error('İstatistikler alınamadı:', error);
    }
  };

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const addBatchPatients = async () => {
    if (!confirm('🎲 5-25 arası random hasta ve reçete eklenecek. Devam edilsin mi?')) {
      return;
    }

    setLoading(true);
    setBatchResult(null);

    try {
      const response = await fetch('http://localhost:8000/api/admin/add-batch', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`,
          'Content-Type': 'application/json'
        }
      });

      if (response.ok) {
        const data = await response.json();
        setBatchResult(data);
        
        // İstatistikleri yeniden çek (gerçek sayılar için)
        fetchStats();

        // 3 saniye sonra sonucu temizle
        setTimeout(() => setBatchResult(null), 5000);
      } else {
        const error = await response.json();
        alert(`❌ Hata: ${error.detail || 'Batch eklenemedi'}`);
      }
    } catch (error) {
      console.error('Batch ekleme hatası:', error);
      alert('❌ Sunucu ile bağlantı kurulamadı');
    } finally {
      setLoading(false);
    }
  };

  const menuItems = [
    {
      title: '👥 Hasta Yönetimi',
      description: `${stats.patients} hasta kaydı - Reçete geçmişi, kronik hastalıklar, alerjiler`,
      badge: stats.patients,
      color: 'from-blue-500 to-blue-600',
      action: () => navigate('/patients')
    },
    {
      title: '💊 Ürün & Stok',
      description: `${stats.products} farklı ilaç - Parol, Augmentin, Coversyl, Lipitor...`,
      badge: stats.products,
      color: 'from-green-500 to-green-600',
      action: () => navigate('/products')
    },
    {
      title: ' Yapay Zeka Analizi',
      description: 'Groq AI ile stok tahmini, trend analizi',
      badge: 'AI',
      color: 'from-orange-500 to-red-600',
      action: () => navigate('/ai-analysis')
    },
    {
      title: '📈 Analitik & Tahminler',
      description: 'Grafikler, trend analizleri, gelecek tahminleri',
      badge: '📊',
      color: 'from-cyan-500 to-blue-600',
      action: () => navigate('/analytics')
    },
    {
      title: '⚠️ Uyarılar',
      description: 'Stok uyarıları ve bildirimler',
      badge: stats.alerts || '0',
      color: 'from-red-500 to-pink-600',
      action: () => navigate('/alerts')
    },
    {
      title: '⚙️ Ayarlar',
      description: 'Sistem ayarları ve konfigürasyon',
      badge: '⚙️',
      color: 'from-gray-500 to-gray-600',
      action: () => navigate('/settings')
    }
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50">
      {/* Header */}
      <div className="bg-white shadow-lg">
        <div className="max-w-7xl mx-auto px-4 py-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">🏥 SmartPharma</h1>
              <p className="text-sm text-gray-600">Eczane Yönetim Sistemi</p>
            </div>
            <div className="flex items-center gap-4">
              <div className="text-right">
                <p className="text-sm font-medium text-gray-900">{user?.email}</p>
                <p className="text-xs text-gray-500">Aktif Kullanıcı</p>
              </div>
              <button
                onClick={handleLogout}
                className="px-4 py-2 bg-red-500 text-white rounded-lg hover:bg-red-600 transition"
              >
                Çıkış Yap
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-4 py-8 sm:px-6 lg:px-8">
        {/* Welcome Banner */}
        <div className="bg-gradient-to-r from-blue-600 to-purple-600 rounded-2xl shadow-xl p-8 mb-8 text-white">
          <div className="flex justify-between items-start">
            <div>
              <h2 className="text-3xl font-bold mb-2">Hoş Geldiniz! 👋</h2>
              <p className="text-lg opacity-90 mb-4">
                {stats.patients} hasta, {stats.products} ürün ve {stats.prescriptions} reçete ile çalışan yapay zeka destekli eczane sisteminiz hazır.
              </p>
              <div className="flex gap-4">
                <div className="bg-white/20 backdrop-blur-sm rounded-lg px-4 py-2">
                  <p className="text-2xl font-bold">{stats.patients}</p>
                  <p className="text-sm opacity-80">Hasta</p>
                </div>
                <div className="bg-white/20 backdrop-blur-sm rounded-lg px-4 py-2">
                  <p className="text-2xl font-bold">{stats.products}</p>
                  <p className="text-sm opacity-80">Ürün</p>
                </div>
                <div className="bg-white/20 backdrop-blur-sm rounded-lg px-4 py-2">
                  <p className="text-2xl font-bold">{stats.prescriptions}</p>
                  <p className="text-sm opacity-80">Reçete</p>
                </div>
              </div>
            </div>
            
            {/* Batch Ekleme Butonu */}
            <div className="flex flex-col gap-2">
              <button
                onClick={addBatchPatients}
                disabled={loading}
                className={`px-6 py-3 rounded-xl font-bold text-white shadow-lg transition-all ${
                  loading 
                    ? 'bg-gray-400 cursor-not-allowed' 
                    : 'bg-gradient-to-r from-green-500 to-emerald-600 hover:from-green-600 hover:to-emerald-700 hover:shadow-2xl transform hover:scale-105'
                }`}
              >
                {loading ? (
                  <span className="flex items-center gap-2">
                    <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                    </svg>
                    Ekleniyor...
                  </span>
                ) : (
                  '🎲 Yeni Batch Ekle'
                )}
              </button>
              <p className="text-xs opacity-80 text-center">5-25 hasta & reçete</p>
            </div>
          </div>

          {/* Batch Sonucu */}
          {batchResult && (
            <div className="mt-4 bg-white/20 backdrop-blur-sm rounded-lg p-4 animate-fadeIn">
              <p className="font-bold mb-2">{batchResult.message}</p>
              <div className="grid grid-cols-4 gap-2 text-sm">
                <div>👤 {batchResult.stats.patients_added} hasta</div>
                <div>📋 {batchResult.stats.prescriptions_added} reçete</div>
                <div>💊 {batchResult.stats.items_added} ilaç</div>
                <div>⚠️ {batchResult.stats.alerts_created} uyarı</div>
              </div>
            </div>
          )}
        </div>

        {/* Menu Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {menuItems.map((item, index) => (
            <div
              key={index}
              onClick={item.action}
              className="bg-white rounded-xl shadow-lg hover:shadow-2xl transition-all duration-300 cursor-pointer transform hover:-translate-y-1 overflow-hidden group"
            >
              <div className={`h-2 bg-gradient-to-r ${item.color}`}></div>
              <div className="p-6">
                <div className="flex justify-between items-start mb-3">
                  <h3 className="text-xl font-bold text-gray-900 group-hover:text-blue-600 transition">
                    {item.title}
                  </h3>
                  <span className={`px-3 py-1 bg-gradient-to-r ${item.color} text-white rounded-full text-sm font-bold`}>
                    {item.badge}
                  </span>
                </div>
                <p className="text-gray-600 text-sm leading-relaxed">
                  {item.description}
                </p>
                <div className="mt-4 pt-4 border-t border-gray-100">
                  <span className="text-blue-600 text-sm font-medium group-hover:underline">
                    Detayları Gör →
                  </span>
                </div>
              </div>
            </div>
          ))}
        </div>

        {/* Info Notice */}
        <div className="mt-8 bg-blue-50 border-l-4 border-blue-500 rounded-lg p-6">
          <div className="flex">
            <div className="flex-shrink-0">
              <svg className="h-6 w-6 text-blue-500" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clipRule="evenodd" />
              </svg>
            </div>
            <div className="ml-3">
              <h3 className="text-sm font-medium text-blue-800">Sistem Bilgisi</h3>
              <div className="mt-2 text-sm text-blue-700">
                <p>
                  ✅ 2065 hasta verisi sisteme yüklendi<br />
                  ✅ 151 Türkçe ilaç eklendi (Parol, Augmentin, Coversyl vb.)<br />
                  ✅ 2500 reçete ve 7608 reçete kalemi hazır<br />
                  🤖 Yapay zeka Groq API ile entegre
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
