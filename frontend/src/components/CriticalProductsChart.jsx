/**
 * KRİTİK ÜRÜNLER BAR CHART
 * En düşük stok seviyesindeki ürünleri gösterir
 */

import React from 'react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend
} from 'chart.js';
import { Bar } from 'react-chartjs-2';

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend
);

export default function CriticalProductsChart({ products }) {
  if (!products || products.length === 0) {
    return (
      <div className="bg-white rounded-xl shadow-lg p-6">
        <h3 className="text-lg font-bold text-gray-900 mb-4">⚠️ Kritik Stok Ürünleri</h3>
        <p className="text-gray-500">Henüz veri yok</p>
      </div>
    );
  }

  const data = {
    labels: products.map(p => p.name.substring(0, 25) + (p.name.length > 25 ? '...' : '')),
    datasets: [
      {
        label: 'Mevcut Stok',
        data: products.map(p => p.current_stock),
        backgroundColor: 'rgba(239, 68, 68, 0.8)',
        borderColor: 'rgb(239, 68, 68)',
        borderWidth: 2,
        barThickness: 'flex',
        maxBarThickness: 40
      },
      {
        label: 'Kritik Eşik',
        data: products.map(p => p.alert_threshold),
        backgroundColor: 'rgba(251, 191, 36, 0.8)',
        borderColor: 'rgb(251, 191, 36)',
        borderWidth: 2,
        barThickness: 'flex',
        maxBarThickness: 40
      }
    ]
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'top',
        labels: {
          font: {
            size: 14,
            weight: 'bold'
          },
          padding: 15,
          usePointStyle: true
        }
      },
      title: {
        display: false,
      },
      tooltip: {
        backgroundColor: 'rgba(0, 0, 0, 0.8)',
        titleFont: {
          size: 14,
          weight: 'bold'
        },
        bodyFont: {
          size: 13
        },
        padding: 12,
        callbacks: {
          label: function(context) {
            return `${context.dataset.label}: ${context.parsed.y} birim`;
          }
        }
      }
    },
    scales: {
      y: {
        beginAtZero: true,
        grid: {
          color: 'rgba(0, 0, 0, 0.1)',
          lineWidth: 1
        },
        ticks: {
          stepSize: 5,
          font: {
            size: 12
          }
        },
        title: {
          display: true,
          text: 'Stok Miktarı',
          font: {
            size: 13,
            weight: 'bold'
          }
        }
      },
      x: {
        grid: {
          display: false
        },
        ticks: {
          font: {
            size: 11
          },
          maxRotation: 45,
          minRotation: 45
        }
      }
    }
  };

  return (
    <div className="bg-white rounded-xl shadow-lg p-6">
      <div className="flex justify-between items-center mb-4">
        <h3 className="text-lg font-bold text-gray-900">⚠️ Kritik Stok Ürünleri</h3>
        <span className="text-sm text-gray-500">En düşük {products.length} ürün</span>
      </div>
      <div style={{ height: '450px' }}>
        <Bar data={data} options={options} />
      </div>
    </div>
  );
}
