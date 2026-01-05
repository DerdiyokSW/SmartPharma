import api from './client';

export const getTrends = () => {
  return api.get('/trends');
};

export const getTrendForProduct = (productId) => {
  return api.get(`/trends/${productId}`);
};

export const generateSummary = (productBarcode, useLlm = false) => {
  return api.post('/ai/summary', {
    product_barcode: productBarcode,
    use_llm: useLlm
  });
};
