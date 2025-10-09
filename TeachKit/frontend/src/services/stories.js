import apiClient from './api';

const storiesService = {
  async getPublicStories() {
    try {
      const response = await apiClient.get(`/stories/public`);
      return response.data;
    } catch (error) {
      console.error('Error fetching public stories:', error);
      throw error;
    }
  },

  async getPublicStory(storyId) {
    try {
      const response = await apiClient.get(`/stories/public/${storyId}`);
      return response.data;
    } catch (error) {
      console.error(`Error fetching public story with id ${storyId}:`, error);
      throw error;
    }
  },

 async getPublicStoryQuestions(storyId) {
    try {
      const response = await apiClient.get(`/stories/public/${storyId}/questions`);
      return response.data;
    } catch (error) {
      console.error(`Error fetching public story questions with story id ${storyId}:`, error);
      throw error;
    }
  },

};

export default storiesService;