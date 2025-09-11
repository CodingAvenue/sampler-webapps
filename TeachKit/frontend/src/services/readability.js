import apiClient from './api';

const readability = {
  async getReadabilityScore(text) {
    try {
      const response = await apiClient.post(`/score`, { text_content: text });
      return response.data;
    } catch (error) {
      console.error('Error getting readability score:', error);
      throw error;
    }
  }
};

export default readability;
