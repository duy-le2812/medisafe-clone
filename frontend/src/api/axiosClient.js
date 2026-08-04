import axios from 'axios';

const axiosClient = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 10000,
});

// Interceptor: Tự động đính kèm Access Token vào mọi request
axiosClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers['Authorization'] = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Interceptor: Xử lý response lỗi 401 (token hết hạn) -> tự động logout
// QUAN TRỌNG: Bỏ qua 401 cho request login vì đó là response hợp lệ khi sai credentials
axiosClient.interceptors.response.use(
  (response) => response,
  (error) => {
    const isLoginRequest = error.config && error.config.url && error.config.url.includes('/auth/login');

    if (error.response && error.response.status === 401 && !isLoginRequest) {
      // Chỉ xóa token và redirect khi 401 xảy ra trên request KHÁC login
      // (nghĩa là token đã hết hạn hoặc không hợp lệ)
      localStorage.removeItem('access_token');
      if (window.location.pathname !== '/login') {
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

export default axiosClient;

