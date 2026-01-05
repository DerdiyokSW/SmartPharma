/**
 * STOK TAHMİN CHART
 * Geçmiş stok verileri + gelecek 7 günün tahmini
 */

import React from 'react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
} from 'chart.js';
import { Line } from 'react-chartjs-2';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
);

export default function StockPredictionChart({ trendData }) {
  if (!trendData || !trendData.history || trendData.history.length === 0) {
    return (
      <div className="bg-white rounded-xl shadow-lg p-6">
        <h3 className="text-lg font-bold text-gray-900 mb-4">🔮 Stok Tahmini</h3>
        <p className="text-gray-500">Ürün seçin</p>
      </div>
    );
  }

  const historyLabels = trendData.history.map(item => {
    const date = new Date(item.date);
    return `${date.getDate()}/${date.getMonth() + 1}`;
  });

  const predictionLabels = trendData.prediction.map(item => {
    const date = new Date(item.date);
    return `${date.getDate()}/${date.getMonth() + 1}`;
  });

  const allLabels = [...historyLabels, ...predictionLabels];

  const historyData = trendData.history.map(item => item.stock);
  const predictionData = new Array(historyLabels.length).fill(null).concat(
    trendData.prediction.map(item => item.stock)
  );

  const data = {
    labels: allLabels,
    datasets: [
      {
        label: 'Geçmiş Stok',
        data: [...historyData, ...new Array(predictionLabels.length).fill(null)],
        borderColor: 'rgb(59, 130, 246)',
        backgroundColor: 'rgba(59, 130, 246, 0.1)',
        fill: true,
        tension: 0.4,
        pointRadius: 5,
        pointHoverRadius: 7,
        borderWidth: 3
      },
      {
        label: 'Tahmin',
        data: predictionData,
        borderColor: 'rgb(251, 191, 36)',
        backgroundColor: 'rgba(251, 191, 36, 0.1)',
        borderDash: [5, 5],
        fill: true,
        tension: 0.4,
        pointRadius: 6,
        pointHoverRadius: 8,
        pointStyle: 'star',
        borderWidth: 3
      },
      {
        label: 'Kritik Eşik',
        data: new Array(allLabels.length).fill(trendData.alert_threshold),
        borderColor: 'rgb(239, 68, 68)',
        backgroundColor: 'rgba(239, 68, 68, 0.05)',
        borderDash: [10, 5],
        borderWidth: 3,
        pointRadius: 0,
        fill: false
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
        display: true,
        text: trendData.product_name,
        font: {
          size: 18,
          weight: 'bold'
        },
        padding: 20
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
          stepSize: 10,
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
          color: 'rgba(0, 0, 0, 0.05)',
          lineWidth: 1
        },
        ticks: {
          font: {
            size: 11
          }
        },
        title: {
          display: true,
          text: 'Tarih',
          font: {
            size: 13,
            weight: 'bold'
          }
        }
      }
    }
  };

  return (
    <div className="bg-white rounded-xl shadow-lg p-6">
      <div className="flex justify-between items-center mb-4">
        <h3 className="text-lg font-bold text-gray-900">🔮 Stok Tahmini - {trendData.product_name}</h3>
        <div className="text-sm">
          <span className="text-gray-600">Mevcut: </span>
          <span className="font-bold text-blue-600">{trendData.current_stock}</span>
          <span className="text-gray-600 mx-2">•</span>
          <span className="text-gray-600">Eşik: </span>
          <span className="font-bold text-red-600">{trendData.alert_threshold}</span>
        </div>
      </div>
      <div style={{ height: '450px' }}>
        <Line data={data} options={options} />
      </div>
    </div>
  );
}
