<template>
  <div class="container">
    <div v-if="isLoading">
      <p>Loading story for exploration...</p>
    </div>
    <div v-else-if="message || !story">
      <p class="status-message">{{ message || 'Could not load the story.' }}</p>
      <router-link to="/profile">Back to Profile</router-link>
    </div>
    <div v-else class="exploration-content">
      <div class="story-header">
        <h2>Exploring Story</h2>
        <RouterLink to="/profile" class="btn">Back to Exploration List</RouterLink>
      </div>

      <h3>Story Text</h3>
      <div class="text-display">
        <pre>{{ story.text_content }}</pre>
      </div>

      <div v-if="questions.length > 0" class="questions-section">
        <h3>Questions</h3>
        <div v-for="(question, index) in questions" :key="question.id" class="question-item">
          <p><strong>{{ index + 1 }}. {{ question.question_text }}</strong></p>
          <div v-if="question.question_type === 'multiple_choice' && question.choices">
            <div v-for="choice in question.choices" :key="choice.id" class="choice-item">
              <input type="radio" :name="`question-${question.id}`" :id="`choice-${choice.id}`" :value="choice.id">
              <label :for="`choice-${choice.id}`">{{ choice.choice_text }}</label>
            </div>
          </div>
          <div v-else>
            <textarea rows="3" placeholder="Your answer..." class="answer-textarea"></textarea>
          </div>
        </div>
        <button @click="submitAnswers" class="btn submit-btn">Submit Answers</button>
      </div>
      <div v-else>
        <p>This story does not have any questions yet.</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRoute, useRouter, RouterLink } from 'vue-router';
import storiesService from '@/services/stories';

const route = useRoute();
const router = useRouter();
const story = ref(null);
const questions = ref([]);
const isLoading = ref(true);
const message = ref('');

onMounted(async () => {
  const storyId = route.params.id;
  try {
    // Using Promise.all to fetch story and questions concurrently
    const [storyData, questionsData] = await Promise.all([
      storiesService.getPublicStory(storyId),
      storiesService.getPublicStoryQuestions(storyId)
    ]);
    story.value = storyData;
    questions.value = questionsData || [];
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

const submitAnswers = () => {
  // This is a placeholder for future implementation
  alert('Submitting answers is not yet implemented.');
};
</script>

<style scoped>
.exploration-content { margin-top: 1rem; }
.story-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.5rem; }
.text-display { background-color: #f8f9fa; border: 1px solid #dee2e6; border-radius: var(--border-radius); padding: 1rem; margin-top: 1rem; max-height: 300px; overflow-y: auto; }
.text-display pre { margin: 0; font-family: inherit; font-size: 1rem; white-space: pre-wrap; word-wrap: break-word; }
.questions-section { margin-top: 2rem; }
.question-item { margin-bottom: 1.5rem; }
.choice-item { margin-bottom: 0.5rem; }
.choice-item input { margin-right: 0.5rem; }
.answer-textarea { width: 100%; padding: 8px; border: 1px solid #ccc; border-radius: var(--border-radius); font-size: 1rem; margin-top: 0.5rem; }
.submit-btn { margin-top: 1rem; font-size: 1.1rem; }
.status-message { color: #d9534f; margin-top: 1rem; }
</style>