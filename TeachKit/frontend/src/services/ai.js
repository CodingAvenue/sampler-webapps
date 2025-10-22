import apiClient from './api';

const aiService = {
  async sample(prompt, provider_id) {
    try {
      const response = await apiClient.post('/ai/sampler', { text: prompt, provider_id: provider_id });
      return response.data;
    } catch (error) {
      console.error('AI sampler error:', error);
      throw error;
    }
  }
};

export default aiService;