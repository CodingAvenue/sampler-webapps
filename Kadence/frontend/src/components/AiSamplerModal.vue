<template>
  <div class="modal-overlay" @click.self="$emit('close')">
    <div class="modal-content">
      <button class="close-button" @click="$emit('close')">&times;</button>
      <h2>
        Question Generator Sampler 
        <span v-if="provider_name" class="provider-badge">{{ provider_name }}</span>
      </h2>
      <p>
        Enter a prompt to get a sample response from our AI. This is a limited preview for
        unauthenticated users.
      </p>
      <textarea
        v-model="promptInput"
        class="text-input"
        rows="5"
        placeholder="Enter your prompt here..."
        :disabled="isLoading"
      ></textarea>
      <button @click="handleGenerate" class="generate-button" :disabled="isLoading">
        {{ isLoading ? 'Generating...' : 'Generate' }}
      </button>

      <div v-if="message && !aiResponse" class="status-message">{{ message }}</div>

      <div v-if="aiResponse && aiResponse.length > 0" class="results-container">
        <p v-if="message" class="status-message">{{ message }}</p>
        <div class="response-display">
          <strong>AI Response:</strong>
          <ul class="ai-response-text">
            <li v-for="(line, index) in aiResponse" :key="index">{{ line }}</li>
          </ul>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import aiService from '@/services/ai';

const props = defineProps({
  provider_name: {
    type: String,
    default: null,
  },

  provider_id: {
    type: Number,
    default: null,
  },
});

defineEmits(['close']);

const promptInput = ref('');
const aiResponse = ref(null);
const message = ref('');
const isLoading = ref(false);

const handleGenerate = async () => {
  if (!promptInput.value.trim()) {
    message.value = 'Please enter a prompt.';
    aiResponse.value = null;
    return;
  }
  isLoading.value = true;
  message.value = 'Generating response...';
  aiResponse.value = null;

  try {
    // Assuming the service returns an object with a 'response' property
    const responseData = await aiService.sample(promptInput.value, props.provider_id);
    aiResponse.value = responseData; // Adjust if API returns a different structure
    message.value = 'Response generated. For full access, please log in.';
  } catch (error) {
    message.value = 'An error occurred. Please try again.';
    aiResponse.value = null;
  } finally {
    isLoading.value = false;
  }
};
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: rgba(0, 0, 0, 0.6);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.modal-content {
  background: var(--color-background);
  padding: var(--spacing-5);
  border-radius: var(--border-radius);
  box-shadow: var(--box-shadow);
  width: 90%;
  max-width: 600px;
  position: relative;
  display: flex;
  flex-direction: column;
  gap: var(--spacing-4);
}

.close-button {
  position: absolute;
  top: var(--spacing-3);
  right: var(--spacing-3);
  background: none;
  border: none;
  font-size: 1.5rem;
  cursor: pointer;
  padding: 0;
  line-height: 1;
  color: var(--color-text);
}

.close-button:hover {
  color: var(--color-dark);
}

.modal-content h2 {
  margin-top: 0;
  margin-bottom: 0;
}

.modal-content p {
  margin: 0;
}

.text-input {
  width: 100%;
  padding: var(--spacing-3);
  border-radius: var(--border-radius);
  border: 1px solid var(--color-border);
  resize: vertical;
}

.generate-button {
  width: 100%;
}

.results-container {
  margin-top: var(--spacing-2);
  max-height: 40vh;
  overflow-y: auto;
  padding-right: var(--spacing-2);
}

.status-message {
  text-align: center;
  margin-top: 0;
  margin-bottom: var(--spacing-3);
}

.response-display {
  background-color: var(--color-light);
  padding: var(--spacing-3);
  border-radius: var(--border-radius);
}

.ai-response-text {
  white-space: pre-wrap; /* To preserve formatting from AI response */
  margin-top: var(--spacing-2);
}

.provider-badge {
  display: inline-block;
  padding: 0.25em 0.6em;
  font-size: 75%;
  font-weight: 700;
  line-height: 1;
  text-align: center;
  white-space: nowrap;
  vertical-align: baseline;
  border-radius: 0.375rem;
  background-color: #e9ecef;
  color: #495057;
  margin-left: 0.5rem;
  text-transform: capitalize;
}
</style>