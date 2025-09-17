import apiClient from './api';

const readabilityService = {
  async getReadabilityScore(text) {
    try {
      const response = await apiClient.post(`/submissions/`, { text: text });
      return response.data;
    } catch (error) {
      console.error('Error getting readability score:', error);
      throw error;
    }
  },
  async sampleReadabilityScore(text) {
    try {
      const response = await apiClient.post(`/readability/sample`, { text: text });
      return response.data;
    } catch (error) {
      console.error('Error getting readability score:', error);
      throw error;
    }
  }
};

export default readabilityService;
