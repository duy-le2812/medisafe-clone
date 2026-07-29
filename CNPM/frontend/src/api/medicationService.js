import axiosClient from './axiosClient';

const medicationService = {
  // Lấy danh sách thuốc
  getAll: async (skip = 0, limit = 100) => {
    const response = await axiosClient.get('/api/medications', {
      params: { skip, limit }
    });
    return response.data;
  },

  // Lấy chi tiết 1 thuốc
  getById: async (id) => {
    const response = await axiosClient.get(`/api/medications/${id}`);
    return response.data;
  },

  // Thêm thuốc mới
  create: async (medication) => {
    const response = await axiosClient.post('/api/medications', medication);
    return response.data;
  },

  // Cập nhật thuốc
  update: async (id, medication) => {
    const response = await axiosClient.put(`/api/medications/${id}`, medication);
    return response.data;
  },

  // Xóa thuốc
  delete: async (id) => {
    await axiosClient.delete(`/api/medications/${id}`);
  },
};

export default medicationService;
