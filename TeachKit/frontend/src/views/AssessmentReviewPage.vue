<template>
  <div class="container">
    <div class="page-header">
      <h2>Story Assessment Review</h2>
      <RouterLink to="/profile" class="btn">Back to Profile</RouterLink>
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

        <div v-if="reviewItems.length > 0" class="answers-list">
          <div v-for="(item, index) in reviewItems" :key="item.answerItem.id" class="answer-item">
            <p><strong>Question {{ index + 1 }}:</strong> {{ item.answerItem.question.question_text }}</p>
            
            <div v-if="item.answerItem.question.question_type === 'multiple_choice'" class="answer-content mcq">
              <p><strong>User's Answer:</strong> {{ item.answerItem.answer.selected_choice_index ?? 'Not answered' }}</p>
              <p :class="item.answerItem.is_correct ? 'correct' : 'incorrect'">
                <strong>Result:</strong> {{ item.answerItem.is_correct ? 'Correct' : 'Incorrect' }}
              </p>
            </div>

            <div v-else class="answer-content short-answer">
              <p><strong>Explorer's Answer:</strong></p>
              <pre class="user-answer-text">{{ item.answerItem.answer_text || 'Not answered' }}</pre>
              <div class="scoring-container">
                <div class="scoring-section">
                  <label :for="`score-${item.answerItem.question.id}`">Score (0-10):</label>
                  <input
                    type="number"
                    :id="`score-${item.answerItem.question.id}`"
                    min="0"
                    max="10"
                    class="score-input"
                    v-model="item.scoreItem.score_value"
                  />
                  <span v-if="item.scoreItem.score_value !== null && item.scoreItem.score_value !== undefined" class="saved-indicator" title="Score has been saved">✔</span>
                </div>
                <textarea
                  :id="`comment-${item.answerItem.question.id}`"
                  class="comment-input"
                  rows="2"
                  placeholder="Add a comment for the score (optional)"
                  v-model="item.scoreItem.score_comments"
                />
              </div>
              <div class="save-action-container">
                <button 
                  :class="['btn', 'btn-sm', 'save-score-btn', completed ? 'btn-danger' : 'btn-secondary']"
                  @click="handleSaveScore(item.answerItem, item.scoreItem)"
                  :disabled="item.answerItem.isSaving"
                >
                  {{ item.answerItem.isSaving ? 'Saving...' : (completed ? 'Revise Score' : 'Save Score') }}
                </button>
                <span v-if="item.answerItem.saveStatusMessage" class="item-status-message" :class="{ 'success': item.answerItem.saveStatusIsSuccess }">
                  {{ item.answerItem.saveStatusMessage }}
                </span>
              </div>
            </div>
          </div>
          <div class="submission-actions">
            <button 
              :class="['btn', completed ? 'btn-danger' : 'btn-primary']"
              @click="showCompleteReviewModal = true"
              :disabled="!allShortAnswersScored"
              title="All short-answer questions must be scored before completing the review."
            >
              {{ completed ? 'Revise Review' : 'Complete Review' }}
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
      :initial-text="completed && review ? review.review_text : ''"
      :completed="completed"
      @close="showCompleteReviewModal = false"
      @save="handleCompleteReview"
    />
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue';
import { useRoute, useRouter, RouterLink } from 'vue-router';
import assessmentReviewsService from '@/services/assessmentReviews';
import CompleteReviewModal from '@/components/CompleteReviewModal.vue';

const route = useRoute();
const router = useRouter();
const review = ref(null);
const isLoading = ref(true);
const message = ref(''); // For page-level errors
const storyText = ref('');
const completed = ref(false);

const showCompleteReviewModal = ref(false);
const isCompletingReview = ref(false);
const completeReviewError = ref('');

const reviewItems = computed(() => {
  if (!review.value || !review.value.assessment.answers || !review.value.scores) {
    return [];
  }

  // Create a map of scores by answer_id for efficient and robust lookup.
  const scoresMap = new Map(review.value.scores.map(score => [score.assessment_answer_id, score]));

  // Combine answers with their corresponding scores.
  return review.value.assessment.answers.map(answer => {
    const scoreItem = scoresMap.get(answer.id) || { 
      assessment_answer_id: answer.id, 
      score_value: null, 
      score_comments: '' 
    };
    return { answerItem: answer, scoreItem: scoreItem };
  });
});

onMounted(async () => {
  const reviewId = route.params.reviewId;
  storyText.value = history.state.storyText;
  completed.value = history.state.completed;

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
        answer.saveStatusMessage = '';
        answer.saveStatusIsSuccess = false;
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

const handleSaveScore = async (answerItem, scoreItem) => {
  answerItem.isSaving = true;
  answerItem.saveStatusMessage = '';
  answerItem.saveStatusIsSuccess = false;

  try {
    const payload = {
      score_value: scoreItem.score_value,
      score_comments: scoreItem.score_comments,
    };
    const updatedAnswer = await assessmentReviewsService.updateAnswerScore(route.params.reviewId, answerItem.id, payload);
    answerItem.saveStatusMessage = 'Score saved successfully!';
    answerItem.saveStatusIsSuccess = true;

    // Find the original score object in the review.value.scores array and update it
    // to ensure reactivity for computed properties like totalScore and reviewProgress.
    const scoreIndex = review.value.scores.findIndex(s => s.assessment_answer_id === answerItem.id);
    if (scoreIndex !== -1) {
      review.value.scores[scoreIndex].score_value = updatedAnswer.score_value;
      review.value.scores[scoreIndex].score_comments = updatedAnswer.score_comments;
    } else {
      // If the score did not exist, add the newly created score object to the array.
      review.value.scores.push(updatedAnswer);
    }
  } catch (error) {
    console.error('Failed to save score:', error);
    answerItem.saveStatusMessage = error.response?.data?.message || 'Failed to save score.';
    answerItem.saveStatusIsSuccess = false;
  } finally {
    answerItem.isSaving = false;
    // Clear the message after a few seconds
    setTimeout(() => {
      answerItem.saveStatusMessage = '';
    }, 3000);
  }
};

const allShortAnswersScored = computed(() => {
  if (!reviewItems.value.length) {
    return false;
  }

  const shortAnswerItems = reviewItems.value.filter(
    item => item.answerItem.question.question_type === 'short_answer'
  );

  if (shortAnswerItems.length === 0) {
    return true; // No short-answer questions to score, so button can be enabled.
  }

  // A score of 0 is valid, so we check for null/undefined.
  return shortAnswerItems.every(item => item.scoreItem.score_value !== null && item.scoreItem.score_value !== undefined);
});

const reviewProgress = computed(() => {
  if (!reviewItems.value.length) {
    return { reviewed: 0, total: 0 };
  }

  const shortAnswerItems = reviewItems.value.filter(
    item => item.answerItem.question.question_type === 'short_answer'
  );

  const reviewedCount = shortAnswerItems.filter(item => item.scoreItem.score_value !== null && item.scoreItem.score_value !== undefined).length;
  return { reviewed: reviewedCount, total: shortAnswerItems.length };
});

const totalScore = computed(() => {
  if (!reviewItems.value.length) {
    return 0;
  }
  return reviewItems.value.reduce((sum, item) => {
    let score = 0;
    if (item.answerItem.question.question_type === 'short_answer') {
      // Use the score from the reactive scoreItem for short answers
      score = Number(item.scoreItem.score_value) || 0;
    } else {
      // Use the pre-calculated score for multiple-choice questions
      score = Number(item.answerItem.score) || 0;
    }
    return sum + score;
  }, 0);
});

const maxPossibleScore = computed(() => {
  if (!review.value?.assessment?.answers) {
    return 0;
  }
  return review.value.assessment.answers.reduce((sum, answer) => {
    // Use max_score from question if available, otherwise fallback.
    return sum + (answer.question.max_score || (answer.question.question_type === 'short_answer' ? 10 : (Number(answer.score) || 0)));
  }, 0);
});

const handleCompleteReview = async (reviewText) => {
  isCompletingReview.value = true;
  completeReviewError.value = '';

  try {
    const payload = { is_pending: false, review_text: reviewText };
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
.save-action-container {
  margin-top: 0.5rem;
  display: flex;
  align-items: center;
  gap: 1rem;
}
.item-status-message {
  font-size: 0.9rem;
  color: #d9534f; /* Error color by default */
}
.item-status-message.success {
  color: #5cb85c;
}
.submission-actions button:disabled {
  cursor: not-allowed;
  opacity: 0.6;
}
.btn-danger {
  background-color: #d9534f;
  border-color: #d9534f;
}
.submission-actions { margin-top: 2rem; padding-top: 1rem; border-top: 1px solid #eee; text-align: right; }
</style>