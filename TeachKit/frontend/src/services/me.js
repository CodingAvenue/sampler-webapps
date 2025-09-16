import apiClient from './api';

const meService = {
  async getMe() {
    try {
      const response = await apiClient.get(`/users/me`);
      return response.data;
    } catch (error) {
      console.error('Error fetching current user:', error);
      throw error;
    }
  },

  async getMySubmissions() {
    try {
      const response = await apiClient.get(`/users/me/submissions`);
      return response.data;
    } catch (error) {
      console.error('Error fetching user submissions:', error);
      throw error;
    }
  },

  async deleteSubmission(submissionId) {
    try {
      const response = await apiClient.delete(`/users/me/submissions/${submissionId}`);
      return response.data;
    } catch (error) {
      console.error('Error deleting submission:', error);
      throw error;
    }
  }
};

export default meService;