import apiClient from './api';

const assessmentsService = {
  async getAssessments(scope = 'open') {
    try {
      const response = await apiClient.get(`/assessments?scope=${scope}`);
      return response.data;
    } catch (error) {
      console.error('Error fetching assessments:', error);
      throw error;
    }
  },

  async getAssessment(assessmentId) {
    try {
      const response = await apiClient.get(`/assessments/${assessmentId}`);
      return response.data;
    } catch (error) {
      console.error(`Error fetching assessment ${assessmentId}:`, error);
      throw error;
    }
  },

  async createAssessment(storyId) {
    try {
      const response = await apiClient.post('/assessments', { story_id: storyId });
      return response.data;
    } catch (error) {
      console.error('Error creating assessment:', error);
      throw error;
    }
  },

  async submitAnswers(assessmentId, answers) {
    try {
      const response = await apiClient.patch(`/assessments/${assessmentId}/answers`, { answers });
      return response.data;
    } catch (error) {
      console.error('Error submitting answers:', error);
      throw error;
    }
  },

  async completeAssessment(assessmentId) {
    try {
      const response = await apiClient.post(`/assessments/${assessmentId}/complete`);
      return response.data;
    } catch (error) {
      console.error('Error completing assessment:', error);
      throw error;
    }
  },

  async deleteAssessment(assessmentId) {
    try {
      const response = await apiClient.delete(`/assessments/${assessmentId}`);
      return response.data;
    } catch (error) {
      console.error(`Error deleting assessment ${assessmentId}:`, error);
      throw error;
    }
  },
};

export default assessmentsService;