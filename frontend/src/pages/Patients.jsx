import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function Patients() {
  const [patients, setPatients] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedPatient, setSelectedPatient] = useState(null);
  const [prescriptions, setPrescriptions] = useState([]);
  const [loadingPrescriptions, setLoadingPrescriptions] = useState(false);
  const navigate = useNavigate();
  const { user } = useAuth();

  useEffect(() => {
    fetchPatients();
  }, []);

  const fetchPatients = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/patients?limit=1000', {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`
        }
      });
      if (response.ok) {
        const data = await response.json();
        setPatients(data);
      }
    } catch (error) {
      console.error('Hasta listesi alınamadı:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchPrescriptions = async (patientId) => {
    setLoadingPrescriptions(true);
    try {
      const response = await fetch(`http://localhost:8000/api/prescriptions?patient_id=${patientId}&limit=1000`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`
        }
      });
      if (response.ok) {
        const data = await response.json();
        setPrescriptions(data);
      }
    } catch (error) {
      console.error('Reçete listesi alınamadı:', error);
    } finally {
      setLoadingPrescriptions(false);
    }
  };

  const handlePatientClick = (patient) => {
    setSelectedPatient(patient);
    fetchPrescriptions(patient.id);
  };

  const filteredPatients = patients.filter(patient =>
    patient.first_name?.toLowerCase().includes(searchTerm.toLowerCase()) ||
    patient.last_name?.toLowerCase().includes(searchTerm.toLowerCase()) ||
    patient.tc_no?.includes(searchTerm)
  );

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
                <h1 className="text-3xl font-bold text-gray-900">👥 Hasta Yönetimi</h1>
                <p className="text-sm text-gray-600">Toplam {patients.length} hasta kaydı</p>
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
            placeholder="Hasta ara... (Ad, Soyad, TC No)"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="w-full px-4 py-3 rounded-lg border border-gray-300 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          />
        </div>

        {/* 2 Kolonlu Layout: Sol - Hastalar, Sağ - Reçeteler */}
        <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
          {/* SOL TARAF: Hasta Listesi */}
          <div className={`${selectedPatient ? 'lg:col-span-2' : 'lg:col-span-5'}`}>
            {loading ? (
              <div className="text-center py-12">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
                <p className="mt-4 text-gray-600">Hastalar yükleniyor...</p>
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-1 gap-4">
                {filteredPatients.map((patient) => (
                  <div
                    key={patient.id}
                    onClick={() => handlePatientClick(patient)}
                    className={`bg-white rounded-xl shadow-lg hover:shadow-2xl transition-all duration-300 p-4 border-l-4 cursor-pointer ${
                      selectedPatient?.id === patient.id ? 'border-purple-500 ring-2 ring-purple-300' : 'border-blue-500'
                    }`}
                  >
                    <div className="flex justify-between items-start mb-3">
                      <h3 className="text-base font-bold text-gray-900">
                        {patient.first_name} {patient.last_name}
                      </h3>
                      <span className="text-xs bg-blue-100 text-blue-800 px-2 py-1 rounded-full">
                        {patient.blood_type}
                      </span>
                    </div>
                    
                    <div className="space-y-1 text-xs text-gray-600">
                      <p><strong>TC:</strong> {patient.tc_no}</p>
                      <p><strong>Yaş:</strong> {new Date().getFullYear() - new Date(patient.birth_date).getFullYear()}</p>
                      <p><strong>Telefon:</strong> {patient.phone}</p>
                    </div>
                  </div>
                ))}
              </div>
            )}

            {!loading && filteredPatients.length === 0 && (
              <div className="text-center py-12">
                <p className="text-gray-600 text-lg">Hasta bulunamadı</p>
              </div>
            )}
          </div>

          {/* SAĞ TARAF: Seçili Hastanın Reçeteleri */}
          {selectedPatient && (
            <div className="lg:col-span-3">
              <div className="bg-white rounded-xl shadow-lg p-6 sticky top-4">
                {/* Hasta Bilgisi Header */}
                <div className="flex justify-between items-start mb-6 pb-4 border-b-2 border-purple-200">
                  <div>
                    <h2 className="text-2xl font-bold text-gray-900">
                      📋 {selectedPatient.first_name} {selectedPatient.last_name}
                    </h2>
                    <p className="text-sm text-gray-600 mt-1">
                      Reçete Geçmişi ({prescriptions.length} reçete)
                    </p>
                  </div>
                  <button
                    onClick={() => setSelectedPatient(null)}
                    className="text-gray-400 hover:text-gray-600 transition"
                  >
                    ✕
                  </button>
                </div>

                {/* Reçete Listesi */}
                {loadingPrescriptions ? (
                  <div className="text-center py-12">
                    <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-purple-600 mx-auto"></div>
                    <p className="mt-4 text-gray-600">Reçeteler yükleniyor...</p>
                  </div>
                ) : prescriptions.length === 0 ? (
                  <div className="text-center py-12">
                    <p className="text-gray-600">Bu hasta için henüz reçete kaydı yok</p>
                  </div>
                ) : (
                  <div className="space-y-4 max-h-[600px] overflow-y-auto pr-2">
                    {prescriptions.map((prescription) => (
                      <div
                        key={prescription.id}
                        className="bg-gradient-to-r from-purple-50 to-indigo-50 rounded-lg p-4 border-l-4 border-purple-500 hover:shadow-md transition"
                      >
                        <div className="flex justify-between items-start mb-3">
                          <h3 className="text-base font-bold text-gray-900">
                            Reçete #{prescription.id}
                          </h3>
                          <span className="text-xs bg-purple-100 text-purple-800 px-2 py-1 rounded-full">
                            {new Date(prescription.prescription_date).toLocaleDateString('tr-TR')}
                          </span>
                        </div>
                        
                        <div className="space-y-2 text-sm text-gray-700">
                          <p><strong>Doktor:</strong> {prescription.doctor_name}</p>
                          {prescription.hospital && (
                            <p><strong>Hastane:</strong> {prescription.hospital}</p>
                          )}
                          <p><strong>Tanı:</strong> {prescription.diagnosis}</p>
                          {prescription.notes && (
                            <p className="text-xs italic text-gray-600 mt-2">{prescription.notes}</p>
                          )}
                          
                          <div className="mt-3 pt-3 border-t border-purple-200 flex items-center justify-between">
                            <span className="text-xs font-semibold text-gray-700">
                              İlaç Sayısı: {prescription.item_count || 0} kalem
                            </span>
                            {prescription.is_fulfilled ? (
                              <span className="text-xs bg-green-100 text-green-800 px-2 py-1 rounded-full">
                                ✓ Karşılandı
                              </span>
                            ) : (
                              <span className="text-xs bg-orange-100 text-orange-800 px-2 py-1 rounded-full">
                                ⏳ Bekliyor
                              </span>
                            )}
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
