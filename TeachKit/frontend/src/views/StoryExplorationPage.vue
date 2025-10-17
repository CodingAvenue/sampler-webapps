<template>
  <div class="container exploration-container">
    <div v-if="isLoading">
      <p>Loading story for exploration...</p>
    </div>
    <div v-else-if="message || !story">
      <p class="status-message" :class="{ success: isSuccessMessage }">{{ message || 'Could not load the story.' }}</p>
      <router-link to="/profile">Back to Profile</router-link>
    </div>
    <div v-else>
      <div class="story-header">
        <h2>Exploring Story</h2>
        <RouterLink to="/profile" class="btn">Back to Exploration List</RouterLink>
      </div>
      <div class="exploration-layout">
        <div class="story-panel">
          <div class="text-display">
            <div class="story-text-header">
              <h3>Story Text</h3>
              <button v-if="isReviewMode && review" @click="showFeedbackModal = true" class="btn btn-secondary">
                See Reviewer's Feedback
              </button>
            </div>
            <pre>{{ story.text_content }}</pre>
          </div>
        </div>

        <div class="questions-panel">
          <div v-if="questions.length > 0 && currentQuestion" class="questions-content-wrapper">
            <h3>Questions</h3>
            <div class="question-progress">
              Question {{ currentQuestionIndex + 1 }} of {{ questions.length }}
            </div>
            <div class="question-item">
              <p><strong>{{ currentQuestion.question_text }}</strong></p>
              <div v-if="isReviewMode && currentQuestionScore" class="score-display">
                <div><strong>Score:</strong> {{ currentQuestionScore.value }}</div>
                <div v-if="currentQuestionScore.comment" class="score-comment">
                  {{ currentQuestionScore.comment }}
                </div>
              </div>
              <div v-if="currentQuestion.question_type === 'multiple_choice' && currentQuestion.choices">
                <div v-for="choice in currentQuestion.choices" :key="choice.id" class="choice-item" :class="{ 'disabled-form': isReviewMode }">
                  <input type="radio" :name="`question-${currentQuestion.id}`" :id="`choice-${choice.id}`" :value="choice.id" v-model="answers[currentQuestion.id].value" :disabled="isReviewMode">
                  <label :for="`choice-${choice.id}`">{{ choice.choice_text }}</label>
                </div>
              </div>
              <div v-else>
                <textarea rows="4" placeholder="Your answer..." class="answer-textarea" v-model="answers[currentQuestion.id].value" :disabled="isReviewMode"></textarea>
              </div>
            </div>
            <div class="question-navigation">
              <button @click="prevQuestion" :disabled="currentQuestionIndex === 0" class="btn">Previous</button>
              <button v-if="currentQuestionIndex < questions.length - 1" @click="nextQuestion" class="btn">Next</button>
              <button v-else @click="submitAnswers" class="btn submit-btn" :disabled="isReviewMode">Submit Answers</button>
            </div>
          </div>
          <div v-else>
            <p class="no-questions-message">This story does not have any questions yet.</p>
          </div>
        </div>
      </div>
    </div>

    <!-- Feedback Modal -->
    <div v-if="showFeedbackModal" class="modal-overlay" @click.self="showFeedbackModal = false">
      <div class="modal-content">
        <div class="modal-header">
          <h3>Reviewer's Feedback</h3>
          <button @click="showFeedbackModal = false" class="close-btn">&times;</button>
        </div>
        <div class="modal-body">
          <pre class="feedback-text">{{ review.review_text || 'No feedback comments were provided.' }}</pre>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue';
import { useRoute, useRouter, RouterLink } from 'vue-router';
import meService from '@/services/me';
import storiesService from '@/services/stories';
import assessmentsService from '@/services/assessments';
import { useExplorationStore } from '@/stores/exploration';

const route = useRoute();
const router = useRouter();
const story = ref(null);
const questions = ref([]);
const review = ref(null);
const isLoading = ref(true);
const message = ref('');
const isSuccessMessage = ref(false);
const isReviewMode = ref(false);
const explorationStore = useExplorationStore();
const showFeedbackModal = ref(false);

onMounted(async () => {
  const storyId = route.params.id;
  const assessmentId = route.params.assessmentId;
  const isPublic = route.query.is_public === 'true';

  if (!assessmentId) {
    message.value = 'No assessment ID provided. Cannot proceed with exploration.';
    isLoading.value = false;
    return;
  }
  try {
    let storyData;
    let assessmentData;

    // Use data from the store if available (from "Check Reviews" flow)
    if (explorationStore.storyForReview && explorationStore.assessmentForReview) {
      storyData = explorationStore.storyForReview;
      assessmentData = explorationStore.assessmentForReview;

      if (assessmentData.reviews?.length > 0 && assessmentData.reviews[0].is_pending === false) {
        review.value = assessmentData.reviews[0];
      }
      // Clear the store data after using it to prevent staleness
      explorationStore.clearReviewData();
    } else {
      // Fetch data from API if not in the store
      storyData = isPublic
        ? await storiesService.getPublicStory(storyId)
        : await meService.getStory(storyId);
      assessmentData = await assessmentsService.getAssessment(assessmentId);
    }
    story.value = storyData;

    // Set review mode if the assessment is already completed
    isReviewMode.value = !!assessmentData.completed_at;

    // Now fetch questions based on whether the story is public.
    const questionsData = storyData.is_public
      ? await storiesService.getPublicStoryQuestions(storyId)
      : await meService.getStoryQuestions(storyId);
    questions.value = questionsData || [];

    const existingAnswersArray = assessmentData.answers || [];

    // Create a map for easy lookup of existing answers by question_id.
    // The map will store an object with the answer's ID and its value.
    const existingAnswersMap = new Map();
    for (const answer of existingAnswersArray) {
      const question = questions.value.find(q => q.id === answer.question_id);
      if (!question) continue;

      const answerData = { id: answer.id, value: null };
      if (question.question_type === 'multiple_choice' && answer.selected_choice_index !== null && question.choices[answer.selected_choice_index]) {
        answerData.value = question.choices[answer.selected_choice_index].id;
      } else if (answer.answer_text !== null) {
        answerData.value = answer.answer_text;
      }
      existingAnswersMap.set(answer.question_id, answerData);
    }

    // Initialize answers, pre-filling with existing answers
    answers.value = Object.fromEntries(
      questions.value.map(q => [q.id, existingAnswersMap.get(q.id) || { id: null, value: null }])
    );

  } catch (error) {
    console.error('Failed to load story for exploration:', error);
    if (error.response?.status === 404) {
      message.value = 'The requested story could not be found.';
    } else {
      message.value = 'An error occurred while loading the story.';
    }
  } finally {
    isLoading.value = false;
  }
});

const currentQuestionIndex = ref(0);
const answers = ref({});

const currentQuestion = computed(() => {
  if (questions.value.length > 0) {
    return questions.value[currentQuestionIndex.value];
  }
  return null;
});

const currentQuestionScore = computed(() => {
  if (!isReviewMode.value || !currentQuestion.value) {
    return null;
  }

  const currentAnswer = answers.value[currentQuestion.value.id];
  if (!currentAnswer || !currentAnswer.id) {
    return null; // No answer submitted for this question.
  }

  // For short-answer questions, the score is in the review.scores array.
  if (currentQuestion.value.question_type === 'short_answer' && review.value?.scores) {
    const scoreData = review.value.scores.find(s => s.assessment_answer_id === currentAnswer.id);
    if (scoreData) {
      return {
        value: scoreData.score_value,
        comment: scoreData.score_comments
      };
    }
    return null;
  }

  // For multiple-choice, the score is on the answer object itself.
  // We need to find the original answer object from the initial fetch.
  const originalAnswer = review.value?.assessment?.answers.find(a => a.id === currentAnswer.id);
  return originalAnswer && originalAnswer.score !== null ? { value: originalAnswer.score, comment: null } : null;
});

const nextQuestion = () => {
  if (currentQuestionIndex.value < questions.value.length - 1) {
    currentQuestionIndex.value++;
  }
};

const prevQuestion = () => {
  if (currentQuestionIndex.value > 0) {
    currentQuestionIndex.value--;
  }
};

const submitAnswers = async () => {
  const assessmentId = route.params.assessmentId;
  if (!assessmentId) {
    message.value = 'Cannot submit answers: Assessment ID is missing.';
    isSuccessMessage.value = false;
    return;
  }

  const formattedAnswers = Object.keys(answers.value).map(questionId => {
    const question = questions.value.find(q => q.id === parseInt(questionId));
    const answerValue = answers.value[questionId].value;

    const answerPayload = {
      question_id: parseInt(questionId),
      answer_text: null,
      selected_choice_index: null,
    };

    if (question && question.question_type === 'multiple_choice') {
      const choiceIndex = question.choices.findIndex(c => c.id === answerValue);
      if (choiceIndex !== -1) {
        answerPayload.selected_choice_index = choiceIndex;
      }
    } else {
      answerPayload.answer_text = answerValue;
    }
    return answerPayload;
  });

  try {
    await assessmentsService.submitAnswers(assessmentId, formattedAnswers);
    message.value = 'Your answers have been submitted successfully!';
    isSuccessMessage.value = true;
    // Redirect user back to their profile page after successful submission
    setTimeout(() => router.push('/profile'), 3000);
  } catch (error) {
    console.error('Failed to submit answers:', error);
    message.value = 'An error occurred while submitting your answers. Please try again.';
    isSuccessMessage.value = false;
  }
};
</script>

<style scoped>
.exploration-container { max-width: 1200px; }
.story-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.5rem; }
.exploration-layout { display: flex; gap: 2rem; }
.story-panel { flex: 1; min-width: 0; }
.questions-panel { flex: 1; display: flex; }
.text-display { background-color: #f8f9fa; border: 1px solid #dee2e6; border-radius: var(--border-radius); padding: 1.5rem; display: flex; flex-direction: column; max-height: 75vh; }
.story-text-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem; }
.story-text-header h3 { margin: 0; }
.story-text-header .btn { padding: 4px 8px; font-size: 0.85rem; }
.text-display pre { margin: 0; font-family: inherit; font-size: 1rem; white-space: pre-wrap; word-wrap: break-word; overflow-y: auto; flex-grow: 1; }
.questions-content-wrapper { display: flex; flex-direction: column; justify-content: space-between; flex-grow: 1; background-color: #fdfdfd; border: 1px solid #eee; border-radius: var(--border-radius); padding: 1.5rem; }
.questions-content-wrapper h3 { margin-top: 0; }
.question-item { margin-bottom: 1.5rem; }
.choice-item { margin-bottom: 0.5rem; }
.choice-item input { margin-right: 0.5rem; }
.answer-textarea { width: 100%; padding: 8px; border: 1px solid #ccc; border-radius: var(--border-radius); font-size: 1rem; margin-top: 0.5rem; }
.score-display {
  color: #d9534f;
  margin-bottom: 0.75rem;
}
.score-comment {
  font-style: italic;
  color: #d9534f;
  margin-top: 0.25rem;
}
.score-display strong { font-weight: 700; }
.status-message { color: #d9534f; margin-top: 1rem; }
.status-message.success { color: #5cb85c; }
.question-progress { font-size: 0.9rem; color: #666; margin-bottom: 1rem; text-align: center; }
.question-navigation { display: flex; justify-content: space-between; margin-top: auto; padding-top: 1rem; border-top: 1px solid #eee; }
.no-questions-message { background-color: #fdfdfd; border: 1px solid #eee; border-radius: var(--border-radius); padding: 1.5rem; text-align: center; flex-grow: 1; }
.disabled-form {
  color: #6c757d;
  cursor: not-allowed;
}

/* Modal Styles */
.modal-overlay { position: fixed; top: 0; left: 0; width: 100%; height: 100%; background-color: rgba(0, 0, 0, 0.6); display: flex; justify-content: center; align-items: center; z-index: 1000; }
.modal-content { background-color: white; padding: 2rem; border-radius: var(--border-radius); width: 90%; max-width: 600px; box-shadow: 0 5px 15px rgba(0,0,0,0.3); position: relative; }
.modal-header { display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #eee; padding-bottom: 1rem; margin-bottom: 1rem; }
.modal-header h3 { margin: 0; }
.close-btn { background: none; border: none; font-size: 1.75rem; cursor: pointer; line-height: 1; padding: 0; }
.modal-body { max-height: 60vh; overflow-y: auto; }
.feedback-text {
  white-space: pre-wrap;
  word-wrap: break-word;
  background-color: #f8f9fa;
  padding: 1rem;
  border-radius: var(--border-radius);
  border: 1px solid #dee2e6;
}
</style>