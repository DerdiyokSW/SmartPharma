import api from './client';

export const updateStock = (productBarcode, quantity, source = 'camera', idempotencyKey = null) => {
  const headers = {};
  if (idempotencyKey) {
    headers['Idempotency-Key'] = idempotencyKey;
  }
  
  return api.post('/stock/update', {
    product_barcode: productBarcode,
    quantity,
    source
  }, { headers });
};

export const getStockStatus = (barcode) => {
  return api.get(`/stock/${barcode}`);
};

export const getStockByProduct = (productId) => {
  return api.get(`/stock/product/${productId}`);
};
