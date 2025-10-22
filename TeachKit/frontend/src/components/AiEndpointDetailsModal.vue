<template>
  <div class="modal-overlay" @click.self="$emit('close')">
    <div class="modal-content">
      <button class="close-button" @click="$emit('close')">&times;</button>
      <h3>AI Endpoint Details</h3>
      <div v-if="isLoading">
        <p>Loading details...</p>
      </div>
      <div v-else-if="errorMessage" class="error-message">
        <p>{{ errorMessage }}</p>
      </div>
      <div v-else-if="endpointDetails" class="details-container">
        <div class="detail-item"><strong>Name:</strong> <span>{{ endpointDetails.name }}</span></div>
        <div class="detail-item"><strong>Host:</strong> <span>{{ endpointDetails.host }}</span></div>
        <div class="detail-item"><strong>Port:</strong> <span>{{ endpointDetails.port }}</span></div>
        <div class="detail-item"><strong>API Endpoint:</strong> <code>{{ endpointDetails.api_endpoint }}</code></div>
        <div class="detail-item"><strong>Model:</strong> <span>{{ endpointDetails.model }}</span></div>
        <div class="detail-item"><strong>Additional Data:</strong><pre>{{ endpointDetails.additional_data }}</pre></div>
      </div>
      <div v-else>
        <p>Details not available for this provider.</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import appSettingsService from '@/services/appSettings';

const props = defineProps({
  provider: {
    type: Number,
    required: true,
  },
});

defineEmits(['close']);

const endpointDetails = ref(null);
const isLoading = ref(true);
const errorMessage = ref('');

onMounted(async () => {
  if (!props.provider) {
    isLoading.value = false;
    errorMessage.value = 'No provider selected.';
    return;
  }
  try {
    endpointDetails.value = await appSettingsService.getAiProviderDetails(props.provider);
  } catch (error) {
    console.error('Failed to fetch endpoint details', error);
    errorMessage.value = 'Failed to load endpoint details.';
  } finally {
    isLoading.value = false;
  }
});
</script>

<style scoped>
.modal-overlay { position: fixed; top: 0; left: 0; width: 100%; height: 100%; background-color: rgba(0, 0, 0, 0.6); display: flex; justify-content: center; align-items: center; z-index: 1000; }
.modal-content { background: var(--color-background); padding: var(--spacing-5); border-radius: var(--border-radius); box-shadow: var(--box-shadow); width: 90%; max-width: 600px; position: relative; }
.close-button { position: absolute; top: var(--spacing-3); right: var(--spacing-3); background: none; border: none; font-size: 1.5rem; cursor: pointer; }
.details-container { margin-top: 1.5rem; }
.detail-item { margin-bottom: 1rem; }
.detail-item strong { display: block; margin-bottom: 0.25rem; }
.detail-item code, .detail-item span { font-family: monospace; }
.detail-item pre {
  background-color: #f8f9fa;
  padding: 1rem;
  border-radius: var(--border-radius);
  border: 1px solid #dee2e6;
  white-space: pre-wrap;
  word-break: break-all;
  margin-top: 0.5rem;
}
.error-message {
  color: var(--color-danger);
  margin-top: 1rem;
}
</style>