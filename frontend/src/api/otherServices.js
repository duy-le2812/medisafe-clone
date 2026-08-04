import axiosClient from './axiosClient';

const scheduleService = {
  getAll: async () => {
    const response = await axiosClient.get('/api/schedules');
    return response.data;
  },

  create: async (schedule) => {
    const response = await axiosClient.post('/api/schedules', schedule);
    return response.data;
  },

  update: async (id, schedule) => {
    const response = await axiosClient.put(`/api/schedules/${id}`, schedule);
    return response.data;
  },

  delete: async (id) => {
    await axiosClient.delete(`/api/schedules/${id}`);
  },
};

const logService = {
  getAll: async () => {
    const response = await axiosClient.get('/api/logs');
    return response.data;
  },

  create: async (log) => {
    const response = await axiosClient.post('/api/logs', log);
    return response.data;
  },
};

const statsService = {
  getCompliance: async (startDate, endDate) => {
    const params = {};
    if (startDate) params.start_date = startDate;
    if (endDate) params.end_date = endDate;

    const response = await axiosClient.get('/api/stats/compliance', { params });
    return response.data;
  },
};

export { scheduleService, logService, statsService };
