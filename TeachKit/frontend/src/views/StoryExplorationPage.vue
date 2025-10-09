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
            <h3>Story Text</h3>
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
              <div v-if="currentQuestion.question_type === 'multiple_choice' && currentQuestion.choices">
                <div v-for="choice in currentQuestion.choices" :key="choice.id" class="choice-item">
                  <input type="radio" :name="`question-${currentQuestion.id}`" :id="`choice-${choice.id}`" :value="choice.id" v-model="answers[currentQuestion.id]">
                  <label :for="`choice-${choice.id}`">{{ choice.choice_text }}</label>
                </div>
              </div>
              <div v-else>
                <textarea rows="4" placeholder="Your answer..." class="answer-textarea" v-model="answers[currentQuestion.id]"></textarea>
              </div>
            </div>
            <div class="question-navigation">
              <button @click="prevQuestion" :disabled="currentQuestionIndex === 0" class="btn">Previous</button>
              <button v-if="currentQuestionIndex < questions.length - 1" @click="nextQuestion" class="btn">Next</button>
              <button v-else @click="submitAnswers" class="btn submit-btn">Submit Answers</button>
            </div>
          </div>
          <div v-else>
            <p class="no-questions-message">This story does not have any questions yet.</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue';
import { useRoute, useRouter, RouterLink } from 'vue-router';
import storiesService from '@/services/stories';
import assessmentsService from '@/services/assessments';

const route = useRoute();
const router = useRouter();
const story = ref(null);
const questions = ref([]);
const isLoading = ref(true);
const message = ref('');
const isSuccessMessage = ref(false);

onMounted(async () => {
  const storyId = route.params.id;
  const assessmentId = route.params.assessmentId;

  if (!assessmentId) {
    message.value = 'No assessment ID provided. Cannot proceed with exploration.';
    isLoading.value = false;
    return;
  }

  try {
    // Using Promise.all to fetch story and questions concurrently
    const [storyData, questionsData] = await Promise.all([
      storiesService.getPublicStory(storyId),
      storiesService.getPublicStoryQuestions(storyId)
    ]);
    story.value = storyData;
    questions.value = questionsData || [];

    // Fetch existing answers for the assessment
    const assessmentData = await assessmentsService.getAssessment(assessmentId);
    const existingAnswers = assessmentData.answers || {};

    console.log('>>>>>.');
    console.log(assessmentId);
    console.log(assessmentData);

    // Initialize answers, pre-filling with existing answers
    answers.value = questions.value.reduce((acc, q) => ({ ...acc, [q.id]: existingAnswers[q.id] || null }), {});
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

  try {
    await assessmentsService.submitAnswers(assessmentId, answers.value);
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
.story-panel { flex: 1; }
.questions-panel { flex: 1; display: flex; }
.text-display { background-color: #f8f9fa; border: 1px solid #dee2e6; border-radius: var(--border-radius); padding: 1.5rem; display: flex; flex-direction: column; max-height: 75vh; }
.text-display h3 { margin-top: 0; }
.text-display pre { margin: 0; font-family: inherit; font-size: 1rem; white-space: pre-wrap; word-wrap: break-word; overflow-y: auto; flex-grow: 1; }
.questions-content-wrapper { display: flex; flex-direction: column; justify-content: space-between; flex-grow: 1; background-color: #fdfdfd; border: 1px solid #eee; border-radius: var(--border-radius); padding: 1.5rem; }
.questions-content-wrapper h3 { margin-top: 0; }
.question-item { margin-bottom: 1.5rem; }
.choice-item { margin-bottom: 0.5rem; }
.choice-item input { margin-right: 0.5rem; }
.answer-textarea { width: 100%; padding: 8px; border: 1px solid #ccc; border-radius: var(--border-radius); font-size: 1rem; margin-top: 0.5rem; }
.status-message { color: #d9534f; margin-top: 1rem; }
.status-message.success { color: #5cb85c; }
.question-progress { font-size: 0.9rem; color: #666; margin-bottom: 1rem; text-align: center; }
.question-navigation { display: flex; justify-content: space-between; margin-top: auto; padding-top: 1rem; border-top: 1px solid #eee; }
.no-questions-message { background-color: #fdfdfd; border: 1px solid #eee; border-radius: var(--border-radius); padding: 1.5rem; text-align: center; flex-grow: 1; }
</style>