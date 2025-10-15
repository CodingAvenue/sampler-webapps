import apiClient from './api';

const usersService = {
  async getExplorers() {
    try {
      const response = await apiClient.get('/users?role=explorer');
      return response.data;
    } catch (error) {
      console.error('Error fetching explorer users:', error);
      throw error;
    }
  },
};

export default usersService;