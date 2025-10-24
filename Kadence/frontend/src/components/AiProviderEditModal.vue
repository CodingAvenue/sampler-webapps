<template>
  <div class="modal-overlay" @click.self="$emit('close')">
    <div class="modal-content">
      <button class="close-button" @click="$emit('close')">&times;</button>
      <h3>Edit AI Provider: {{ editableProvider.name }}</h3>

      <form @submit.prevent="handleSave">
        <div class="form-group">
          <label for="name">Provider Name</label>
          <input type="text" id="name" v-model="editableProvider.name" required />
        </div>
        <div class="form-group">
          <label for="api_key">API Key</label>
          <input type="password" id="api_key" v-model="editableProvider.api_key" placeholder="Leave blank to keep current key" />
        </div>
        <div class="form-group">
          <label for="host">Host</label>
          <input type="text" id="host" v-model="editableProvider.host" required />
        </div>
        <div class="form-group">
          <label for="port">Port</label>
          <input type="number" id="port" v-model="editableProvider.port" required />
        </div>
        <div class="form-group">
          <label for="api_endpoint">API Endpoint</label>
          <input type="text" id="api_endpoint" v-model="editableProvider.api_endpoint" required />
        </div>
        <div class="form-group">
          <label for="model">Model</label>
          <input type="text" id="model" v-model="editableProvider.model" required />
        </div>
        <div class="form-group">
          <label for="additional_data">Additional Data (JSON)</label>
          <textarea id="additional_data" v-model="additionalDataString" rows="4"></textarea>
        </div>

        <p v-if="errorMessage" class="status-message">{{ errorMessage }}</p>

        <div class="modal-actions">
          <button type="button" class="btn-cancel" @click="$emit('close')">Cancel</button>
          <button type="submit" class="btn" :disabled="isSaving">
            {{ isSaving ? 'Saving...' : 'Save Changes' }}
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue';
import appSettingsService from '@/services/appSettings';

const props = defineProps({
  provider: {
    type: Object,
    required: true,
  },
});

const emit = defineEmits(['close', 'provider-updated']);

const editableProvider = ref({});
const additionalDataString = ref('');
const isSaving = ref(false);
const errorMessage = ref('');

watch(
  () => props.provider,
  (newProvider) => {
    editableProvider.value = { ...newProvider, api_key: '' };
    additionalDataString.value = JSON.stringify(newProvider.additional_data, null, 2);
  },
  { immediate: true, deep: true }
);

const handleSave = async () => {
  isSaving.value = true;
  errorMessage.value = '';
  try {
    const payload = { ...editableProvider.value };
    if (!payload.api_key) {
      delete payload.api_key;
    }
    payload.additional_data = JSON.parse(additionalDataString.value);

    await appSettingsService.updateAiProvider(editableProvider.value.id, payload);
    emit('provider-updated');
  } catch (error) {
    if (error instanceof SyntaxError) {
      errorMessage.value = 'Additional Data is not valid JSON.';
    } else {
      errorMessage.value = error.response?.data?.detail || 'Failed to update provider.';
    }
    console.error('Error updating provider:', error);
  } finally {
    isSaving.value = false;
  }
};
</script>

<style scoped>
/* Reusing styles from AiProviderCreateModal */
.modal-overlay { position: fixed; top: 0; left: 0; width: 100%; height: 100%; background-color: rgba(0, 0, 0, 0.6); display: flex; justify-content: center; align-items: center; z-index: 1000; }
.modal-content { background: var(--color-background); padding: var(--spacing-5); border-radius: var(--border-radius); box-shadow: var(--box-shadow); width: 90%; max-width: 600px; position: relative; max-height: 90vh; overflow-y: auto; }
.close-button { position: absolute; top: var(--spacing-3); right: var(--spacing-3); background: none; border: none; font-size: 1.5rem; cursor: pointer; }
.modal-actions { display: flex; justify-content: flex-end; gap: 1rem; margin-top: 1.5rem; }
.btn-cancel { background-color: transparent; color: var(--color-text); border: 1px solid var(--color-border); }
.btn-cancel:hover { background-color: var(--color-light); }
.form-group { margin-bottom: 1rem; }
.form-group label { display: block; margin-bottom: 0.5rem; font-weight: bold; }
.form-group input, .form-group textarea { width: 100%; padding: var(--spacing-2) var(--spacing-3); border: 1px solid var(--color-border); border-radius: var(--border-radius); box-sizing: border-box; }
.form-group textarea { resize: vertical; }
.status-message { color: #d9534f; margin-top: 1rem; }
</style>