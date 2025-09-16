import apiClient from './api';

const aiService = {
  async sample(prompt) {
    try {
      const response = await apiClient.post('/ai/sampler', { text: prompt });
      return response.data;
    } catch (error) {
      console.error('AI sampler error:', error);
      throw error;
    }
  }
};

export default aiService;