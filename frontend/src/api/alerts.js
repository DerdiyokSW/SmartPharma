import api from './client';

export const getAlerts = (params = {}) => {
  return api.get('/alerts', { params });
};

export const acknowledgeAlert = (alertId) => {
  return api.post(`/alerts/${alertId}/ack`);
};

export const getAlert = (alertId) => {
  return api.get(`/alerts/${alertId}`);
};
