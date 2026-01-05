/**
 * ANALİTİK VE TAHMİN SAYFASI
 * Tüm grafikleri ve tahminleri gösterir
 */

import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import CriticalProductsChart from '../components/CriticalProductsChart';
import PrescriptionTrendsChart from '../components/PrescriptionTrendsChart';
import PatientDemographicsChart from '../components/PatientDemographicsChart';
import StockPredictionChart from '../components/StockPredictionChart';

export default function Analytics() {
  const [loading, setLoading] = useState(true);
  const [dashboardData, setDashboardData] = useState(null);
  const [selectedProductId, setSelectedProductId] = useState(null);
  const [productTrend, setProductTrend] = useState(null);
  const [products, setProducts] = useState([]);
  const navigate = useNavigate();
  const { user } = useAuth();

  useEffect(() => {
    fetchDashboardData();
    fetchProducts();
  }, []);

  const fetchDashboardData = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/analytics/dashboard-summary');
      if (response.ok) {
        const data = await response.json();
        setDashboardData(data);
      }
    } catch (error) {
      console.error('Dashboard data fetch error:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchProducts = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/products?limit=10000');
      if (response.ok) {
        const data = await response.json();
        // Ürünleri alfabetik sırala
        const sortedProducts = data.sort((a, b) => a.name.localeCompare(b.name, 'tr'));
        setProducts(sortedProducts);
      }
    } catch (error) {
      console.error('Products fetch error:', error);
    }
  };

  const fetchProductTrend = async (productId) => {
    try {
      const response = await fetch(`http://localhost:8000/api/analytics/stock-trend/${productId}`);
      if (response.ok) {
        const data = await response.json();
        setProductTrend(data);
      }
    } catch (error) {
      console.error('Product trend fetch error:', error);
    }
  };

  const handleProductSelect = (e) => {
    const productId = parseInt(e.target.value);
    setSelectedProductId(productId);
    if (productId) {
      fetchProductTrend(productId);
    } else {
      setProductTrend(null);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Veriler yükleniyor...</p>
        </div>
      </div>
    );
  }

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
                <h1 className="text-3xl font-bold text-gray-900">📊 Analitik & Tahminler</h1>
                <p className="text-sm text-gray-600">Veri görselleştirme ve gelecek tahminleri</p>
              </div>
            </div>
            <div className="flex items-center gap-4">
              <button
                onClick={() => navigate('/ai-analysis')}
                className="px-4 py-2 bg-gradient-to-r from-orange-500 to-red-600 text-white rounded-lg hover:shadow-lg transition font-medium text-sm"
              >
                🤖 AI Analiz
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
      <div className="max-w-7xl mx-auto px-4 py-8 sm:px-6 lg:px-8">
        {/* Info Banner */}
        <div className="bg-gradient-to-r from-blue-600 to-purple-600 rounded-2xl shadow-xl p-6 mb-8 text-white">
          <h2 className="text-2xl font-bold mb-2">📈 Gerçek Zamanlı Analitik</h2>
          <p className="text-lg opacity-90">
            Stok tahminleri, trend analizleri ve iş zekası raporları
          </p>
        </div>

        {/* Stok Tahmin Grafiği (Ürün Seçimi) */}
        <div className="mb-8">
          <div className="bg-white rounded-xl shadow-lg p-6 mb-4">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              🔮 Ürün Stok Tahmini
            </label>
            <select
              value={selectedProductId || ''}
              onChange={handleProductSelect}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value="">-- Ürün Seçin ({products.length} ürün) --</option>
              {products.map(product => (
                <option key={product.id} value={product.id}>
                  {product.name} (Stok: {product.current_stock || 0})
                </option>
              ))}
            </select>
          </div>
          {productTrend && <StockPredictionChart trendData={productTrend} />}
        </div>

        {/* Grafik Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
          {/* Kritik Ürünler */}
          <CriticalProductsChart 
            products={dashboardData?.critical_products || []} 
          />

          {/* Reçete Trendleri */}
          <PrescriptionTrendsChart 
            trendsData={dashboardData?.prescription_trends || {}} 
          />
        </div>

        {/* Hasta Demografikleri */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <PatientDemographicsChart 
            demographics={dashboardData?.patient_demographics || {}} 
          />

          {/* İstatistik Kartları */}
          <div className="grid grid-cols-2 gap-4">
            <div className="bg-gradient-to-br from-blue-500 to-blue-600 rounded-xl shadow-lg p-6 text-white">
              <div className="text-3xl mb-2">📦</div>
              <div className="text-3xl font-bold mb-1">
                {dashboardData?.critical_products?.length || 0}
              </div>
              <div className="text-sm opacity-90">Kritik Ürün</div>
            </div>

            <div className="bg-gradient-to-br from-green-500 to-green-600 rounded-xl shadow-lg p-6 text-white">
              <div className="text-3xl mb-2">📋</div>
              <div className="text-3xl font-bold mb-1">
                {dashboardData?.prescription_trends?.total || 0}
              </div>
              <div className="text-sm opacity-90">Toplam Reçete</div>
            </div>

            <div className="bg-gradient-to-br from-purple-500 to-purple-600 rounded-xl shadow-lg p-6 text-white">
              <div className="text-3xl mb-2">👥</div>
              <div className="text-3xl font-bold mb-1">
                {dashboardData?.patient_demographics?.total || 0}
              </div>
              <div className="text-sm opacity-90">Toplam Hasta</div>
            </div>

            <div className="bg-gradient-to-br from-orange-500 to-orange-600 rounded-xl shadow-lg p-6 text-white">
              <div className="text-3xl mb-2">📊</div>
              <div className="text-3xl font-bold mb-1">
                {dashboardData?.prescription_trends?.avg_per_day?.toFixed(1) || 0}
              </div>
              <div className="text-sm opacity-90">Ort. Reçete/Gün</div>
            </div>
          </div>
        </div>

        {/* Bilgi Notu */}
        <div className="mt-8 bg-blue-50 border-l-4 border-blue-500 rounded-lg p-6">
          <div className="flex">
            <div className="flex-shrink-0">
              <svg className="h-6 w-6 text-blue-500" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clipRule="evenodd" />
              </svg>
            </div>
            <div className="ml-3">
              <p className="text-sm text-blue-700">
                <strong>Tahminler:</strong> Linear regression algoritması ile hesaplanır. 
                Geçmiş 90 günün verisini kullanarak gelecek 7 günü tahmin eder.
                Gerçek stok değişimleri ve batch eklemeleri ile otomatik güncellenir.
                Grafikler detaylı zaman aralığında tüm ürün verilerini gösterir.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
