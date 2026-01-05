/**
 * REÇETE TRENDLERİ LINE CHART
 * Günlük reçete sayılarını zaman içinde gösterir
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

export default function PrescriptionTrendsChart({ trendsData }) {
  if (!trendsData || !trendsData.daily_counts || trendsData.daily_counts.length === 0) {
    return (
      <div className="bg-white rounded-xl shadow-lg p-6">
        <h3 className="text-lg font-bold text-gray-900 mb-4">📋 Reçete Trendleri</h3>
        <p className="text-gray-500">Henüz reçete verisi yok</p>
      </div>
    );
  }

  const data = {
    labels: trendsData.daily_counts.map(item => {
      const date = new Date(item.date);
      return `${date.getDate()}/${date.getMonth() + 1}`;
    }),
    datasets: [
      {
        label: 'Günlük Reçete Sayısı',
        data: trendsData.daily_counts.map(item => item.count),
        borderColor: 'rgb(59, 130, 246)',
        backgroundColor: 'rgba(59, 130, 246, 0.1)',
        fill: true,
        tension: 0.4,
        pointRadius: 4,
        pointHoverRadius: 6,
        borderWidth: 3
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
            return `${context.parsed.y} reçete`;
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
          stepSize: 1,
          font: {
            size: 12
          }
        },
        title: {
          display: true,
          text: 'Reçete Sayısı',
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
        <h3 className="text-lg font-bold text-gray-900">📋 Reçete Trendleri</h3>
        <div className="text-sm text-gray-500">
          <span className="font-semibold">{trendsData.total}</span> toplam reçete
          <span className="mx-2">•</span>
          <span className="font-semibold">{trendsData.avg_per_day}</span> ort/gün
        </div>
      </div>
      <div style={{ height: '450px' }}>
        <Line data={data} options={options} />
      </div>
    </div>
  );
}
