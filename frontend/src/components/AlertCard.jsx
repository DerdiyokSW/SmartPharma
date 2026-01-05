import React from 'react';

export default function AlertCard({ alert, onAcknowledge }) {
  const getSeverityColor = (severity) => {
    switch (severity) {
      case 'high':
        return 'bg-red-100 border-red-500 text-red-900';
      case 'medium':
        return 'bg-yellow-100 border-yellow-500 text-yellow-900';
      case 'low':
        return 'bg-blue-100 border-blue-500 text-blue-900';
      default:
        return 'bg-gray-100 border-gray-500 text-gray-900';
    }
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('tr-TR', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  return (
    <div className={`border-l-4 p-4 rounded shadow ${getSeverityColor(alert.severity)}`}>
      <div className="flex justify-between items-start">
        <div className="flex-1">
          <h3 className="font-bold text-lg mb-2">
            {alert.alert_type === 'low_stock' ? 'Dusuk Stok' : 'Trend Riski'}
          </h3>
          
          <div className="text-sm mb-2">
            <p className="font-semibold">Urun ID: {alert.product_id}</p>
            {alert.pharmacy_id && (
              <p className="text-gray-600">Eczane: {alert.pharmacy_id}</p>
            )}
            {alert.payload && (
              <p className="text-gray-600">
                Detay: {JSON.stringify(alert.payload)}
              </p>
            )}
          </div>
          
          <p className="text-xs text-gray-600 mt-2">
            {formatDate(alert.created_at)}
          </p>
        </div>
        
        {alert.is_active && !alert.acknowledged && (
          <button
            onClick={() => onAcknowledge(alert.id)}
            className="ml-4 px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 transition whitespace-nowrap"
          >
            Onayla
          </button>
        )}
      </div>
    </div>
  );
}
