import apiClient from './api';

const usersService = {
  async getAllUsers() {
    try {
      const response = await apiClient.get(`/users/`);
      return response.data;
    } catch (error) {
      console.error('Error fetching users:', error);
      throw error;
    }
  },

  async createUser(userData) {
    try {
      const response = await apiClient.post(`/users/`, userData);
      return response.data;
    } catch (error) {
      console.error('Error creating user:', error);
      throw error;
    }
  },

  async updateUser(userId, userData) {
    try {
      const { username, email, role, password } = userData;
      const payload = { username, email, role };
      if (password) {
        payload.password = password;
      }

      const response = await apiClient.put(`/users/${userId}`, payload);
      return response.data;
    } catch (error) {
      console.error('Error updating user:', error);
      throw error;
    }
  },

  async deleteUser(userId) {
    try {
      const response = await apiClient.delete(`/users/${userId}`);
      return response.data;
    } catch (error) {
      console.error('Error deleting user:', error);
      throw error;
    }
  },

  async getExplorers() {
    try {
      const response = await apiClient.get('/users?role=explorer');
      return response.data;
    } catch (error) {
      console.error('Error fetching explorer users:', error);
      throw error;
    }
  },

  async getMyCreatedExplorers() {
    try {
      const response = await apiClient.get('/users/my-created');
      return response.data;
    } catch (error) {
      console.error('Error fetching my created explorer users:', error);
      throw error;
    }
  },
};

export default usersService;