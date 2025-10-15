<template>
  <div class="container">
    <div class="page-header">
      <h2>Story Assessment Review</h2>
      <RouterLink to="/profile" class="btn">Back to Profile</RouterLink>
      <p v-if="statusMessage" class="status-message" :class="{ 'success': isSuccess }">{{ statusMessage }}</p>
    </div>

    <div v-if="isLoading">
      <p>Loading review...</p>
    </div>
    <div v-else-if="message || !review">
      <p class="status-message">{{ message || 'Could not load the review.' }}</p>
    </div>
    <div v-else class="review-layout">
      <div class="story-panel">
        <div class="text-display">
          <h3>Story Text</h3>
          <pre>{{ storyText }}</pre>
        </div>
      </div>

      <div class="review-panel">
        <h3>Reviewing Answers for: {{ review.assessment.explorer.username }}</h3>
        <div class="score-summary">
          <h4>Total Score: {{ totalScore }} / {{ maxPossibleScore }} </h4>
          <p>Answers Reviewed: {{ reviewProgress.reviewed }} / {{ reviewProgress.total }}</p>
        </div>

        <div v-if="review.assessment.answers.length > 0" class="answers-list">
          <div v-for="(item, index) in review.assessment.answers" :key="item.id" class="answer-item">
            <p><strong>Question {{ index + 1 }}:</strong> {{ item.question.question_text }}</p>
            
            <div v-if="item.question.question_type === 'multiple_choice'" class="answer-content mcq">
              <p><strong>User's Answer:</strong> {{ item.answer.selected_choice_index || 'Not answered' }}</p>
              <p :class="item.answer.is_correct ? 'correct' : 'incorrect'">
                <strong>Result:</strong> {{ item.is_correct ? 'Correct' : 'Incorrect' }}
              </p>
            </div>

            <div v-else class="answer-content short-answer">
              <p><strong>Explorer's Answer:</strong></p>
              <pre class="user-answer-text">{{ item.answer_text || 'Not answered' }}</pre>
              <div class="scoring-container">
                <div class="scoring-section">
                  <label :for="`score-${item.question.id}`">Score (0-10):</label>
                  <input
                    type="number"
                    :id="`score-${item.question.id}`"
                    min="0"
                    max="10"
                    class="score-input"
                    placeholder="Score"
                    v-model="item.score"
                  />
                  <span v-if="item.isSaved" class="saved-indicator" title="Score has been saved">✔</span>
                </div>
                <textarea
                  :id="`comment-${item.question.id}`"
                  class="comment-input"
                  rows="2"
                  placeholder="Add a comment for the score (optional)"
                  v-model="item.score_comment"
                />
              </div>
              <button 
                class="btn btn-secondary btn-sm save-score-btn" 
                @click="handleSaveScore(item)"
                :disabled="item.isSaving"
              >
                {{ item.isSaving ? 'Saving...' : 'Save Score' }}
              </button>
            </div>
          </div>
          <div class="submission-actions">
            <button 
              class="btn btn-primary" 
              @click="showCompleteReviewModal = true"
              :disabled="!allShortAnswersScored"
              title="All short-answer questions must be scored before completing the review."
            >
              Complete Review
            </button>
          </div>
        </div>
        <div v-else>
          <p>This assessment has no answers to review.</p>
        </div>
      </div>
    </div>
    <CompleteReviewModal
      v-if="showCompleteReviewModal"
      :is-saving="isCompletingReview"
      :error-message="completeReviewError"
      @close="showCompleteReviewModal = false"
      @save="handleCompleteReview"
    />
  </div>
</template>

<script setup>
import { ref, onMounted, computed, watch } from 'vue';
import { useRoute, useRouter, RouterLink } from 'vue-router';
import assessmentReviewsService from '@/services/assessmentReviews';
import CompleteReviewModal from '@/components/CompleteReviewModal.vue';

const route = useRoute();
const router = useRouter();
const review = ref(null);
const isLoading = ref(true);
const message = ref(''); // For page-level errors
const statusMessage = ref(''); // For feedback on actions
const isSuccess = ref(false);
const storyText = ref('');

const showCompleteReviewModal = ref(false);
const isCompletingReview = ref(false);
const completeReviewError = ref('');

onMounted(async () => {
  const reviewId = route.params.reviewId;
  storyText.value = history.state.storyText;

  if (!reviewId) {
    message.value = 'No assessment ID provided.';
    isLoading.value = false;
    return;
  }

  try {
    review.value = await assessmentReviewsService.getStoryAssessmentReview(reviewId);
    // Initialize isSaving state for each answer to manage button state
    if (review.value && review.value.assessment && review.value.assessment.answers) {
      review.value.assessment.answers.forEach(answer => {
        answer.isSaving = false;
        // A score is considered 'saved' if it has a non-null value upon loading.
        answer.isSaved = answer.score !== null && answer.score !== undefined;
      });
    }
  } catch (error) {
    console.error('Failed to load review:', error);
    if (error.response?.status === 404) {
      message.value = 'The requested review could not be found.';
    } else {
      message.value = 'An error occurred while loading the review.';
    }
  } finally {
    isLoading.value = false;
  }
});

const handleSaveScore = async (answerItem) => {
  answerItem.isSaving = true;
  statusMessage.value = '';
  isSuccess.value = false;

  try {
    const payload = {
      score_value: answerItem.score,
      score_comments: answerItem.score_comment,
    };
    // Assuming the service takes reviewId and answerId
    const updatedAnswer = await assessmentReviewsService.updateAnswerScore(route.params.reviewId, answerItem.id, payload);
    statusMessage.value = 'Score saved successfully!';
    isSuccess.value = true;

    console.log('>>>>>');
    console.log(updatedAnswer);
    console.log('<<<<<');


    // Update the local answer item with the response from the server
    answerItem.score = updatedAnswer.score_value;
    answerItem.score_comment = updatedAnswer.score_comments;
    // A score is considered 'saved' if it has a non-null value.
    answerItem.isSaved = updatedAnswer.score !== null && updatedAnswer.score !== undefined;
  } catch (error) {
    console.error('Failed to save score:', error);
    statusMessage.value = error.response?.data?.message || 'Failed to save score. Please try again.';
    isSuccess.value = false;
  } finally {
    answerItem.isSaving = false;
    // Clear the message after a few seconds
    setTimeout(() => {
      statusMessage.value = '';
    }, 3000);
  }
};

const allShortAnswersScored = computed(() => {
  if (!review.value?.assessment?.answers) {
    return false;
  }

  const shortAnswers = review.value.assessment.answers.filter(
    answer => answer.question.question_type === 'short_answer'
  );

  if (shortAnswers.length === 0) {
    return true; // No short-answer questions to score, so button can be enabled.
  }

  // A score of 0 is valid, so we check for null/undefined.
  return shortAnswers.every(answer => answer.score !== null && answer.score !== undefined);
});

const reviewProgress = computed(() => {
  if (!review.value?.assessment?.answers) {
    return { reviewed: 0, total: 0 };
  }

  const shortAnswers = review.value.assessment.answers.filter(
    answer => answer.question.question_type === 'short_answer'
  );

  const reviewedCount = shortAnswers.filter(
    answer => answer.score !== null && answer.score !== undefined
  ).length;

  return { reviewed: reviewedCount, total: shortAnswers.length };
});

const totalScore = computed(() => {
  if (!review.value?.assessment?.answers) {
    return 0;
  }
  return review.value.assessment.answers.reduce((sum, answer) => {
    // Ensure score is a number before adding; treat null/undefined as 0.
    return sum + (Number(answer.score) || 0);
  }, 0);
});

const maxPossibleScore = computed(() => {
  const numQuestions = review.value?.assessment?.answers?.length || 0;
  return numQuestions * 10; // Assuming each question is worth a maximum of 10 points.
});

const handleCompleteReview = async (reviewText) => {
  isCompletingReview.value = true;
  completeReviewError.value = '';

  try {
    const payload = { review_text: reviewText };
    await assessmentReviewsService.completeReview(route.params.reviewId, payload);

    // On success
    showCompleteReviewModal.value = false;
    // Redirect back to the profile page
    router.push('/profile');

  } catch (error) {
    console.error('Failed to complete review:', error);
    completeReviewError.value = error.response?.data?.message || 'An unexpected error occurred. Please try again.';
  } finally {
    isCompletingReview.value = false;
  }
};
</script>

<style scoped>
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.5rem; }
.page-header .status-message { margin: 0; padding: 0.5rem 1rem; border-radius: var(--border-radius); color: white; }
.page-header .status-message.success { background-color: #5cb85c; }
.review-layout { display: flex; gap: 2rem; }
.story-panel { flex: 1; }
.review-panel { flex: 1.5; }
.text-display { background-color: #f8f9fa; border: 1px solid #dee2e6; border-radius: var(--border-radius); padding: 1.5rem; max-height: 80vh; display: flex; flex-direction: column; }
.text-display h3 { margin-top: 0; }
.text-display pre { margin: 0; font-family: inherit; font-size: 1rem; white-space: pre-wrap; word-wrap: break-word; overflow-y: auto; }
.review-panel h3 { margin-top: 0; }
.score-summary {
  background-color: #e9ecef;
  padding: 0.75rem 1.25rem;
  border-radius: var(--border-radius);
  margin-bottom: 1.5rem;
}
.score-summary p {
  margin: 0.25rem 0 0;
  font-size: 0.9rem;
  color: #6c757d;
}
.score-summary h4 { margin: 0; }
.answers-list { display: flex; flex-direction: column; gap: 1.5rem; }
.answer-item { border: 1px solid #eee; border-radius: var(--border-radius); padding: 1rem; background-color: #fdfdfd; }
.answer-item p { margin-top: 0; }
.answer-content.mcq .correct { color: #5cb85c; }
.answer-content.mcq .incorrect { color: #d9534f; }
.user-answer-text { background-color: #f0f0f0; padding: 0.5rem; border-radius: var(--border-radius); white-space: pre-wrap; word-wrap: break-word; margin-top: 0.5rem; }
.scoring-container { display: flex; flex-direction: column; gap: 0.5rem; margin-top: 1rem; }
.scoring-section { display: flex; align-items: center; gap: 0.5rem; }
.score-input, .comment-input {
  padding: 8px;
  border: 1px solid #ccc;
  border-radius: var(--border-radius);
  font-size: 1rem;
  box-sizing: border-box;
}
.score-input { width: 100px; }
.comment-input { width: 100%; resize: vertical; }
.btn-sm { font-size: 0.8rem; padding: 4px 8px; }
.saved-indicator {
  color: #5cb85c;
  font-weight: bold;
}
.save-score-btn {
  margin-top: 0.5rem;
  align-self: flex-start;
}
.submission-actions button:disabled {
  cursor: not-allowed;
  opacity: 0.6;
}
.submission-actions { margin-top: 2rem; padding-top: 1rem; border-top: 1px solid #eee; text-align: right; }
.status-message { color: #d9534f; } /* For errors */
.status-message.success { color: #5cb85c; } /* For success */
</style>