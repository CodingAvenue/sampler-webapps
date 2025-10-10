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

  async getMyStories() {
    try {
      const response = await apiClient.get(`/stories`);
      return response.data;
    } catch (error) {
      console.error('Error fetching user stories:', error);
      throw error;
    }
  },

  async getSubmission(submissionId) {
    try {
      const response = await apiClient.get(`/stories/${submissionId}`);
      return response.data;
    } catch (error) {
      console.error('Error fetching submission:', error);
      throw error;
    }
  },

  async getSubmissionQuestions(submissionId) {
    try {
      const response = await apiClient.get(`/stories/${submissionId}/questions`);
      return response.data;
    } catch (error) {
      console.error('Error fetching submission questions:', error);
      throw error;
    }
  },

  async generateSubmissionQuestions(submissionId, options) {
    try {
      const response = await apiClient.post(`/stories/${submissionId}/questions`, options);
      return response.data;
    } catch (error) {
      console.error('Error generating submission questions:', error);
      throw error;
    }
  },

  async lockSubmissionQuestion(submissionId, questionId) {
    try {
      // This will toggle the lock state on the backend
      const response = await apiClient.patch(`/stories/${submissionId}/questions/${questionId}/lock`);
      return response.data;
    } catch (error) {
      console.error('Error toggling lock for submission question:', error);
      throw error;
    }
  },

  async toggleSubmissionPublic(submissionId) {
    try {
      // This will toggle the public state on the backend
      const response = await apiClient.patch(`/stories/${submissionId}/public`);
      return response.data;
    } catch (error) {
      console.error('Error toggling public for submission:', error);
      throw error;
    }
  },

  async updateSubmission(submissionId, submissionData) {
    try {
      const response = await apiClient.put(`/stories/${submissionId}`, submissionData);
      return response.data;
    } catch (error) {
      console.error('Error updating submission:', error);
      throw error;
    }
  },

  async updateSubmissionQuestion(submissionId, questionId, questionData) {
    try {
      const response = await apiClient.patch(`/stories/${submissionId}/questions/${questionId}`, questionData);
      return response.data;
    } catch (error) {
      console.error('Error updating submission question:', error);
      throw error;
    }
  },

  async deleteSubmissionQuestion(submissionId, questionId) {
    try {
      const response = await apiClient.delete(`/stories/${submissionId}/questions/${questionId}`);
      return response.data;
    } catch (error) {
      console.error('Error deleting submission question:', error);
      throw error;
    }
  },

  async deleteSubmission(submissionId) {
    try {
      const response = await apiClient.delete(`/stories/${submissionId}`);
      return response.data;
    } catch (error) {
      console.error('Error deleting submission:', error);
      throw error;
    }
  }
};

export default meService;