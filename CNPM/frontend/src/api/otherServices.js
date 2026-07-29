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
  getCompliance: async () => {
    const response = await axiosClient.get('/api/stats/compliance');
    return response.data;
  },
};

export { scheduleService, logService, statsService };
