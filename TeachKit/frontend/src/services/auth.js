import apiClient from './api';

const auth = {
  async login(username, password) {
    try {
      const response = await apiClient.post(`/auth/login`, {
        username: username,
        password: password
      });
      if (response.data.access_token) {
        localStorage.setItem('user', JSON.stringify(response.data));
      }
      return response.data;
    } catch (error) {
      console.error('Login error:', error);
      throw error;
    }
  },

  logout() {
    localStorage.removeItem('user');
  },

  getCurrentUser() {
    return JSON.parse(localStorage.getItem('user'));
  }
};

export default auth;
