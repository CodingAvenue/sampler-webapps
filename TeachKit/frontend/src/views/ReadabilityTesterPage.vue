<script setup>
import { ref } from 'vue';
import readabilityService from '@/services/readability';
import { useAuthStore } from '@/stores/auth';

const authStore = useAuthStore();
const textInput = ref('');
const scores = ref(null);
const message = ref('');

const handleTest = async () => {
  message.value = 'Calculating scores...';
  scores.value = null;

  try {
    const response = await readabilityService.getReadabilityScore(textInput.value);
    scores.value = response.scores;
    message.value = response.message;
  } catch (error) {
    message.value = 'Failed to get scores. Please try again.';
  }
};
</script>

<template>
  <div class="container">
    <h2>Readability Tester</h2>
    <p v-if="!authStore.isAuthenticated" class="warning-message">
      You must be logged in to use this feature.
    </p>

    <div class="form-group">
      <label for="text-input">Enter text to analyze:</label>
      <textarea id="text-input" v-model="textInput" rows="10"></textarea>
    </div>

    <button @click="handleTest" :disabled="!authStore.isAuthenticated">
      Get Readability Scores
    </button>

    <div v-if="scores" class="results-container">
      <h3>Results:</h3>
      <ul>
        <li v-for="(score, key) in scores" :key="key">
          <strong>{{ key }}:</strong> {{ score }}
        </li>
      </ul>
    </div>
    
    <p v-if="message" class="status-message">{{ message }}</p>
  </div>
</template>

<style scoped></style>
