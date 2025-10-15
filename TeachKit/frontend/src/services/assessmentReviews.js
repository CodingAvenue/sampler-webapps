import apiClient from './api';
 
const assessmentReviewsService = {
  async getStoryAssessmentReviews() {
    try {
      // This assumes an endpoint exists to fetch assessments pending review for the current user (as a creator/admin).
      const response = await apiClient.get('/reviews/story-assessment-reviews');
      return response.data;
    } catch (error) {
      console.error('Error fetching assessment reviews:', error);
      throw error;
    }
  },

  async getStoryAssessmentReview(reviewId) {
    try {
      // This endpoint should return the assessment details, including the story, user, questions, and the user's answers.
      const response = await apiClient.get(`/reviews/${reviewId}/detail`);
      return response.data;
    } catch (error) {
      console.error(`Error fetching review with id ${reviewId}:`, error);
      throw error;
    }
  },

  async updateAnswerScore(reviewId, answerId, scoreData) {
    try {
      // This endpoint will create or update the score and comment for a specific answer.
      const response = await apiClient.patch(`/reviews/${reviewId}/answers/${answerId}/score`, scoreData);
      return response.data; // The backend should return the updated answer object
    } catch (error) {
      console.error(`Error updating score for answer ${answerId} in review ${reviewId}:`, error);
      throw error;
    }
  },

  async completeReview(reviewId, reviewData) {
    try {
      const response = await apiClient.patch(`/reviews/${reviewId}/complete`, reviewData);
      return response.data;
    } catch (error) {
      console.error(`Error completing review ${reviewId}:`, error);
      throw error;
    }
  },
};
 
export default assessmentReviewsService;