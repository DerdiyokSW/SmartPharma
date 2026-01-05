import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function Products() {
  const [products, setProducts] = useState([]);
  const [stockRecords, setStockRecords] = useState({});
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const navigate = useNavigate();
  const { user } = useAuth();

  useEffect(() => {
    fetchProducts();
  }, []);

  const fetchProducts = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/products', {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`
        }
      });
      if (response.ok) {
        const data = await response.json();
        setProducts(data);
        
        // Artık API'den current_stock geliyor, ayrı fetch gereksiz
        const stockData = {};
        for (const product of data) {
          stockData[product.id] = product.current_stock || 0;
        }
        setStockRecords(stockData);
      }
    } catch (error) {
      console.error('Ürün listesi alınamadı:', error);
    } finally {
      setLoading(false);
    }
  };

  const filteredProducts = products.filter(product =>
    product.name?.toLowerCase().includes(searchTerm.toLowerCase()) ||
    product.barcode?.includes(searchTerm) ||
    product.category?.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const getStockStatus = (quantity, threshold) => {
    if (quantity === 0) return { text: 'Tükendi', color: 'bg-red-500', textColor: 'text-red-800', bgColor: 'bg-red-100' };
    if (quantity <= threshold * 0.5) return { text: 'Kritik', color: 'bg-orange-500', textColor: 'text-orange-800', bgColor: 'bg-orange-100' };
    if (quantity <= threshold) return { text: 'Düşük', color: 'bg-yellow-500', textColor: 'text-yellow-800', bgColor: 'bg-yellow-100' };
    return { text: 'Normal', color: 'bg-green-500', textColor: 'text-green-800', bgColor: 'bg-green-100' };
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
                <h1 className="text-3xl font-bold text-gray-900">💊 Ürün & Stok Yönetimi</h1>
                <p className="text-sm text-gray-600">Toplam {products.length} ürün</p>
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
        {/* Search Bar */}
        <div className="mb-6">
          <input
            type="text"
            placeholder="Ürün ara... (İsim, Barkod, Kategori)"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="w-full px-4 py-3 rounded-lg border border-gray-300 focus:ring-2 focus:ring-green-500 focus:border-transparent"
          />
        </div>

        {/* Product List */}
        {loading ? (
          <div className="text-center py-12">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-green-600 mx-auto"></div>
            <p className="mt-4 text-gray-600">Ürünler yükleniyor...</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {filteredProducts.map((product) => {
              const quantity = stockRecords[product.id] || 0;
              const status = getStockStatus(quantity, product.alert_threshold);
              
              return (
                <div
                  key={product.id}
                  className="bg-white rounded-xl shadow-lg hover:shadow-2xl transition-all duration-300 p-6 border-l-4 border-green-500"
                >
                  <div className="flex justify-between items-start mb-4">
                    <h3 className="text-lg font-bold text-gray-900">
                      {product.name}
                    </h3>
                    <span className={`text-xs ${status.bgColor} ${status.textColor} px-2 py-1 rounded-full font-semibold`}>
                      {status.text}
                    </span>
                  </div>
                  
                  <div className="space-y-2 text-sm text-gray-600">
                    <p><strong>Barkod:</strong> {product.barcode}</p>
                    {product.category && <p><strong>Kategori:</strong> {product.category}</p>}
                    {product.unit_price && (
                      <p><strong>Fiyat:</strong> ₺{product.unit_price.toFixed(2)}</p>
                    )}
                    
                    <div className="mt-4 pt-4 border-t border-gray-100">
                      <div className="flex justify-between items-center">
                        <span className="text-xs font-semibold text-gray-700">Stok Durumu:</span>
                        <span className="text-lg font-bold text-gray-900">{quantity}</span>
                      </div>
                      <div className="mt-2 w-full bg-gray-200 rounded-full h-2">
                        <div
                          className={`h-2 rounded-full ${status.color}`}
                          style={{
                            width: `${Math.min((quantity / (product.alert_threshold * 2)) * 100, 100)}%`
                          }}
                        ></div>
                      </div>
                      <p className="text-xs text-gray-500 mt-1">
                        Eşik: {product.alert_threshold}
                      </p>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        )}

        {!loading && filteredProducts.length === 0 && (
          <div className="text-center py-12">
            <p className="text-gray-600 text-lg">Ürün bulunamadı</p>
          </div>
        )}
      </div>
    </div>
  );
}
