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
};
 
export default assessmentReviewsService;