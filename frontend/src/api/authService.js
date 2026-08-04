import axiosClient from './axiosClient';

const authService = {
  // Đăng nhập: gửi username (hoặc email) + password dạng form-data
  // Backend FastAPI dùng OAuth2PasswordRequestForm nên cần x-www-form-urlencoded
  login: async (username, password) => {
    const params = new URLSearchParams();
    params.append('username', username);
    params.append('password', password);

    const response = await axiosClient.post('/api/auth/login', params, {
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded'
      }
    });
    return response.data; // { access_token: "...", token_type: "bearer" }
  },

  // Đăng ký tài khoản mới
  register: async (username, email, password, confirmPassword) => {
    const response = await axiosClient.post('/api/auth/register', {
      username,
      email,
      password,
      confirm_password: confirmPassword,
    });
    return response.data;
  },

  // Lấy thông tin user đang đăng nhập (cần token)
  getMe: async () => {
    const response = await axiosClient.get('/api/auth/me');
    return response.data;
  },
};

export default authService;
