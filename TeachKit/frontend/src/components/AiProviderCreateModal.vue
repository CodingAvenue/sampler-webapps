<template>
  <div class="modal-overlay" @click.self="$emit('close')">
    <div class="modal-content">
      <button class="close-button" @click="$emit('close')">&times;</button>
      <h3>Add New AI Provider</h3>

      <form @submit.prevent="handleSave">
        <div class="form-group">
          <label for="name">Provider Name</label>
          <input type="text" id="name" v-model="newProvider.name" required />
        </div>
        <div class="form-group">
          <label for="api_key">API Key</label>
          <input type="password" id="api_key" v-model="newProvider.api_key" required />
        </div>
        <div class="form-group">
          <label for="host">Host</label>
          <input type="text" id="host" v-model="newProvider.host" required />
        </div>
        <div class="form-group">
          <label for="port">Port</label>
          <input type="number" id="port" v-model="newProvider.port" required />
        </div>
        <div class="form-group">
          <label for="api_endpoint">API Endpoint</label>
          <input type="text" id="api_endpoint" v-model="newProvider.api_endpoint" required />
        </div>
        <div class="form-group">
          <label for="model">Model</label>
          <input type="text" id="model" v-model="newProvider.model" required />
        </div>
        <div class="form-group">
          <label for="additional_data">Additional Data (JSON)</label>
          <textarea id="additional_data" v-model="newProvider.additional_data" rows="4" :placeholder="additionalDataHint"></textarea>
        </div>

        <p v-if="errorMessage" class="status-message">{{ errorMessage }}</p>

        <div class="modal-actions">
          <button type="button" class="btn-cancel" @click="$emit('close')">Cancel</button>
          <button type="submit" class="btn" :disabled="isSaving">
            {{ isSaving ? 'Saving...' : 'Add Provider' }}
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue';
import apiClient from '@/services/api'; // Using apiClient directly for simplicity

const emit = defineEmits(['close', 'provider-added']);

const newProvider = ref({
  name: '',
  api_key: '',
  host: '',
  port: 443,
  api_endpoint: '',
  model: '',
  additional_data: '',
});

const isSaving = ref(false);
const errorMessage = ref('');
const additionalDataHint = JSON.stringify({
  "custom_headers": {
    "Authorization": "Bearer YOUR_API_KEY"
  },
  "response_data_path": ["content", 0, "text"],
  "payload_template": {
    "model": "{model}",
    "messages": [
      {
        "role": "user",
        "content": "{prompt}"
      }
    ],
    "max_tokens": 2048,
    "response_data_path": ["content", 0, "text"],
  }
}, null, 2);

onMounted(() => {
    newProvider.value.additional_data = additionalDataHint;
});


const handleSave = async () => {
  isSaving.value = true;
  errorMessage.value = '';
  try {
    // Parse additional_data to ensure it's valid JSON and send it as an object
    const parsedAdditionalData = JSON.parse(newProvider.value.additional_data);

    const providerDataToSend = { ...newProvider.value };
    providerDataToSend.additional_data = parsedAdditionalData;

    // The API endpoint for creating a provider is assumed to be /ai-providers/
    await apiClient.post('/ai-providers/', providerDataToSend);
    emit('provider-added');
  } catch (error) {
    if (error instanceof SyntaxError) {
      errorMessage.value = 'Additional Data is not valid JSON.';
    } else {
      errorMessage.value = error.response?.data?.detail || 'Failed to add provider. Please check the details.';
    }
    console.error('Error adding provider:', error);
  } finally {
    isSaving.value = false;
  }
};
</script>

<style scoped>
/* Reusing styles from other modals for consistency */
.modal-overlay { position: fixed; top: 0; left: 0; width: 100%; height: 100%; background-color: rgba(0, 0, 0, 0.6); display: flex; justify-content: center; align-items: center; z-index: 1000; }
.modal-content { background: var(--color-background); padding: var(--spacing-5); border-radius: var(--border-radius); box-shadow: var(--box-shadow); width: 90%; max-width: 600px; position: relative; max-height: 90vh; overflow-y: auto; }
.close-button { position: absolute; top: var(--spacing-3); right: var(--spacing-3); background: none; border: none; font-size: 1.5rem; cursor: pointer; }
.modal-actions { display: flex; justify-content: flex-end; gap: 1rem; margin-top: 1.5rem; }
.btn-cancel { background-color: transparent; color: var(--color-text); border: 1px solid var(--color-border); }
.btn-cancel:hover { background-color: var(--color-light); }
.form-group { margin-bottom: 1rem; }
.form-group label { display: block; margin-bottom: 0.5rem; font-weight: bold; }
.form-group input, .form-group textarea {
  width: 100%; padding: var(--spacing-2) var(--spacing-3);
  border: 1px solid var(--color-border); border-radius: var(--border-radius);
  box-sizing: border-box;
}
.form-group textarea { resize: vertical; }
.status-message { color: #d9534f; margin-top: 1rem; }
</style>