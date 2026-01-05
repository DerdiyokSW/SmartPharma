/**
 * HASTA DEMOGRAFİKLERİ PIE CHART
 * Hasta yaş gruplarının dağılımını gösterir
 */

import React from 'react';
import {
  Chart as ChartJS,
  ArcElement,
  Tooltip,
  Legend
} from 'chart.js';
import { Pie } from 'react-chartjs-2';

ChartJS.register(ArcElement, Tooltip, Legend);

export default function PatientDemographicsChart({ demographics }) {
  if (!demographics || !demographics.age_groups || demographics.age_groups.length === 0) {
    return (
      <div className="bg-white rounded-xl shadow-lg p-6">
        <h3 className="text-lg font-bold text-gray-900 mb-4">👥 Hasta Demografikleri</h3>
        <p className="text-gray-500">Henüz hasta verisi yok</p>
      </div>
    );
  }

  const data = {
    labels: demographics.age_groups.map(group => `${group.range} yaş`),
    datasets: [
      {
        label: 'Hasta Sayısı',
        data: demographics.age_groups.map(group => group.count),
        backgroundColor: [
          'rgba(59, 130, 246, 0.8)',   // Mavi
          'rgba(16, 185, 129, 0.8)',   // Yeşil
          'rgba(251, 191, 36, 0.8)',   // Sarı
          'rgba(239, 68, 68, 0.8)',    // Kırmızı
          'rgba(139, 92, 246, 0.8)'    // Mor
        ],
        borderColor: [
          'rgb(59, 130, 246)',
          'rgb(16, 185, 129)',
          'rgb(251, 191, 36)',
          'rgb(239, 68, 68)',
          'rgb(139, 92, 246)'
        ],
        borderWidth: 3
      }
    ]
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'bottom',
        labels: {
          font: {
            size: 14,
            weight: 'bold'
          },
          padding: 15,
          usePointStyle: true,
          pointStyle: 'circle'
        }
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
            const total = demographics.total;
            const value = context.parsed;
            const percentage = ((value / total) * 100).toFixed(1);
            return `${context.label}: ${value} kişi (${percentage}%)`;
          }
        }
      }
    }
  };

  return (
    <div className="bg-white rounded-xl shadow-lg p-6">
      <div className="flex justify-between items-center mb-4">
        <h3 className="text-lg font-bold text-gray-900">👥 Hasta Demografikleri</h3>
        <span className="text-sm text-gray-500">Toplam: {demographics.total} hasta</span>
      </div>
      <div style={{ height: '450px' }}>
        <Pie data={data} options={options} />
      </div>
    </div>
  );
}
