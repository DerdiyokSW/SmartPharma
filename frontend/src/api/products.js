import api from './client';

export const getProducts = (params = {}) => {
  return api.get('/products', { params });
};

export const getProductByBarcode = (barcode) => {
  return api.get(`/products/${barcode}`);
};

export const createProduct = (productData) => {
  return api.post('/products', productData);
};

export const updateProduct = (productId, productData) => {
  return api.put(`/products/${productId}`, productData);
};

export const deleteProduct = (productId) => {
  return api.delete(`/products/${productId}`);
};
