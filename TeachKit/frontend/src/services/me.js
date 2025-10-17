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

  async updateMe(userData) {
    try {
      const response = await apiClient.put(`/users/me`, userData);
      return response.data;
    } catch (error) {
      console.error('Error updating current user:', error);
      throw error;
    }
  },

  async getMyStories() {
    try {
      const response = await apiClient.get(`/stories`);
      return response.data;
    } catch (error) {
      console.error('Error fetching user stories:', error);
      throw error;
    }
  },

  async getStoriesSharedWithMe() {
    try {
      const response = await apiClient.get(`/stories/shared-with-me`);
      return response.data;
    } catch (error) {
      console.error('Error fetching shared stories:', error);
      throw error;
    }
  },


  async getStory(storyId) {
    try {
      const response = await apiClient.get(`/stories/${storyId}`);
      return response.data;
    } catch (error) {
      console.error('Error fetching story:', error);
      throw error;
    }
  },

  async getStoryQuestions(storyId) {
    try {
      const response = await apiClient.get(`/stories/${storyId}/questions`);
      return response.data;
    } catch (error) {
      console.error('Error fetching story questions:', error);
      throw error;
    }
  },

  async generateStoryQuestions(storyId, options) {
    try {
      const response = await apiClient.post(`/stories/${storyId}/questions`, options);
      return response.data;
    } catch (error) {
      console.error('Error generating story questions:', error);
      throw error;
    }
  },

  async lockStoryQuestion(storyId, questionId) {
    try {
      // This will toggle the lock state on the backend
      const response = await apiClient.patch(`/stories/${storyId}/questions/${questionId}/lock`);
      return response.data;
    } catch (error) {
      console.error('Error toggling lock for story question:', error);
      throw error;
    }
  },

  async toggleStoryPublic(storyId) {
    try {
      // This will toggle the public state on the backend
      const response = await apiClient.patch(`/stories/${storyId}/public`);
      return response.data;
    } catch (error) {
      console.error('Error toggling public for story:', error);
      throw error;
    }
  },

  async updateStory(storyId, storyData) {
    try {
      const response = await apiClient.put(`/stories/${storyId}`, storyData);
      return response.data;
    } catch (error) {
      console.error('Error updating story:', error);
      throw error;
    }
  },

  async updateStoryQuestion(storyId, questionId, questionData) {
    try {
      const response = await apiClient.patch(`/stories/${storyId}/questions/${questionId}`, questionData);
      return response.data;
    } catch (error) {
      console.error('Error updating story question:', error);
      throw error;
    }
  },

  async deleteStoryQuestion(storyId, questionId) {
    try {
      const response = await apiClient.delete(`/stories/${storyId}/questions/${questionId}`);
      return response.data;
    } catch (error) {
      console.error('Error deleting story question:', error);
      throw error;
    }
  },

  async deleteStory(storyId) {
    try {
      const response = await apiClient.delete(`/stories/${storyId}`);
      return response.data;
    } catch (error) {
      console.error('Error deleting story:', error);
      throw error;
    }
  },

  async assignGroupsToStory(storyId, groupIds) {
    try {
      const response = await apiClient.post(`/stories/${storyId}/groups`, { group_ids: groupIds });
      return response.data;
    } catch (error) {
      console.error('Error assigning groups to story:', error);
      throw error;
    }
  },
};

export default meService;