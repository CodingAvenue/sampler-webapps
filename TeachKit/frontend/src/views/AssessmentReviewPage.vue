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
              <div class="scoring-section">
                <label :for="`score-${item.question.id}`">Score (0-10):</label>
                <input
                  type="number"
                  :id="`score-${item.question.id}`"
                  min="0"
                  max="10"
                  class="score-input"
                  placeholder="Score"
                />
                <button class="btn btn-secondary btn-sm">Save Score</button>
              </div>
            </div>
          </div>
          <div class="submission-actions">
            <button class="btn btn-primary">Complete Review</button>
          </div>
        </div>
        <div v-else>
          <p>This assessment has no answers to review.</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRoute, RouterLink } from 'vue-router';
import assessmentReviewsService from '@/services/assessmentReviews';

const route = useRoute();
const review = ref(null);
const isLoading = ref(true);
const message = ref('');
const storyText = ref('');

onMounted(async () => {
  const reviewId = route.params.reviewId;
  storyText.value = history.state.storyText;

  console.log('Review ID:', reviewId);

  if (!reviewId) {
    message.value = 'No assessment ID provided.';
    isLoading.value = false;
    return;
  }

  try {
    review.value = await assessmentReviewsService.getStoryAssessmentReview(reviewId);

    console.log('Review:', review.value);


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
.answers-list { display: flex; flex-direction: column; gap: 1.5rem; }
.answer-item { border: 1px solid #eee; border-radius: var(--border-radius); padding: 1rem; background-color: #fdfdfd; }
.answer-item p { margin-top: 0; }
.answer-content.mcq .correct { color: #5cb85c; }
.answer-content.mcq .incorrect { color: #d9534f; }
.user-answer-text { background-color: #f0f0f0; padding: 0.5rem; border-radius: var(--border-radius); white-space: pre-wrap; word-wrap: break-word; margin-top: 0.5rem; }
.scoring-section { display: flex; align-items: center; gap: 0.5rem; margin-top: 1rem; }
.score-input { width: 80px; padding: 5px; }
.btn-sm { font-size: 0.8rem; padding: 4px 8px; }
.submission-actions { margin-top: 2rem; padding-top: 1rem; border-top: 1px solid #eee; text-align: right; }
.status-message { color: #d9534f; }
</style>