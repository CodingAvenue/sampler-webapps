import apiClient from './api';

const assessmentsService = {
  /**
   * Create a new assessment for a story.
   * @param {string} storyId The ID of the story to create an assessment for.
   * @returns {Promise<object>} The newly created assessment object.
   */
  async createAssessment(storyId) {
    try {
      const response = await apiClient.post('/assessments/', { story_id: storyId });
      return response.data;
    } catch (error) {
      console.error('Error creating assessment:', error);
      throw error;
    }
  },

  /**
   * Get the current user's assessments, with optional filtering by status.
   * @param {string} status Filter assessments by status: 'all', 'completed', or 'open'.
   * @returns {Promise<Array>} A list of assessments.
   */
  async getAssessments(status = 'all') {
    try {
      const response = await apiClient.get('/assessments/', {
        params: status === 'all' ? {} : { status },
      });
      return response.data;
    } catch (error) {
      console.error('Error fetching assessments:', error);
      throw error;
    }
  },

  async getAssessment(assessmentId) {

    console.log('>>>API>>>');
    console.log(assessmentId);

    try {
      const response = await apiClient.get(`/assessments/${assessmentId}`);
      return response.data;
    } catch (error) {
      console.error(`Error fetching assessment ${assessmentId}:`, error);
      throw error;
    }
  },

  async submitAnswers(assessmentId, answers) {
    try {
      const response = await apiClient.post(`/assessments/${assessmentId}/answers`, { answers });
      return response.data;
    } catch (error) {
      console.error(`Error submitting answers for assessment ${assessmentId}:`, error);
      throw error;
    }
  },

  async completeAssessment(assessmentId) {
    try {
      const response = await apiClient.post(`/assessments/${assessmentId}/complete`);
      return response.data;
    } catch (error) {
      console.error(`Error completing assessment ${assessmentId}:`, error);
      throw error;
    }
  },
};

export default assessmentsService;
