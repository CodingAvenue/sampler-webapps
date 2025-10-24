<template>
  <div class="container">
    <!-- Page Header -->
    <div class="page-header">
      <h2>App Settings</h2>
      <RouterLink to="/profile" class="btn">Back to Profile</RouterLink>
    </div>

    <div v-if="isLoading" class="loading-message">
      <p>Loading settings...</p>
    </div>
    <div v-else>
      <form @submit.prevent="handleSetProvider">
        <div class="form-group">
          <div class="provider-label-header">
            <label for="default-ai-provider">Default AI Service Provider:</label>
            <button type="button" @click="showAddProviderModal = true" class="btn">Add Provider</button>
          </div>
          <div class="provider-actions">
            <select id="default-ai-provider" v-model="settings.default_ai_provider">
              <option v-for="provider in aiProviders" :key="provider.id" :value="provider.id">
                {{ provider.name }} ({{ provider.host }})
              </option>
            </select>
            <button type="button" @click="showEditProviderModal = true" class="btn btn-secondary">Edit</button>
            <button type="button" @click="showEndpointDetailsModal = true" class="btn btn-secondary">View</button>
            <button type="button" @click="showAiSamplerModal = true" class="btn btn-success">Preview</button>
            <button type="submit" class="btn btn-primary" :disabled="isSaving">
              {{ isSaving ? 'Saving...' : 'Set Provider As Default' }}
            </button>
          </div>
        </div>

        <p v-if="message" :class="['status-message', isSuccess ? 'success' : 'error']">{{ message }}</p>
      </form>
    </div>

    <!-- AI Sampler Modal for Preview -->
    <AiSamplerModal
      v-if="showAiSamplerModal"
      @close="showAiSamplerModal = false"
      :provider_name="selectedProvider?.name"
      :provider_id="selectedProvider?.id"
    />

    <AiEndpointDetailsModal
      v-if="showEndpointDetailsModal"
      @close="showEndpointDetailsModal = false"
      :provider="selectedProvider?.id"
    />

    <AiProviderCreateModal
      v-if="showAddProviderModal"
      @close="showAddProviderModal = false"
      @provider-added="handleProviderAdded"
    />

    <AiProviderEditModal
      v-if="showEditProviderModal && selectedProvider"
      :provider="selectedProvider"
      @close="showEditProviderModal = false"
      @provider-updated="handleProviderUpdated"
    />
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue';
import { RouterLink } from 'vue-router';
import appSettingsService from '@/services/appSettings'; // Assuming this service exists
import { useAuthStore } from '@/stores/auth';
import AiSamplerModal from '@/components/AiSamplerModal.vue';
import AiEndpointDetailsModal from '@/components/AiEndpointDetailsModal.vue';
import AiProviderCreateModal from '@/components/AiProviderCreateModal.vue';
import AiProviderEditModal from '@/components/AiProviderEditModal.vue';

const authStore = useAuthStore();

const settings = ref({
  default_ai_provider: '',
});
const aiProviders = ref([]);
const isLoading = ref(true);
const isSaving = ref(false);
const message = ref('');
const isSuccess = ref(false);
const showAiSamplerModal = ref(false);
const showEndpointDetailsModal = ref(false);
const showAddProviderModal = ref(false);
const showEditProviderModal = ref(false);

const selectedProvider = computed(() =>
  aiProviders.value.find(p => p.id === settings.value.default_ai_provider)
);

const fetchData = async () => {
  isLoading.value = true;
  message.value = '';
  try {
    const [fetchedProviders] = await Promise.all([
      appSettingsService.getAiProviders(),
    ]);
    aiProviders.value = fetchedProviders || [];

    // Find the default provider and set it as the selected value.
    const defaultProvider = aiProviders.value.find(p => p.is_default);
    if (defaultProvider) {
      settings.value.default_ai_provider = defaultProvider.id;
    }
  } catch (error) {
    if (error.response && error.response.status === 401) {
      authStore.logout();
    } else {
      message.value = 'Failed to load app settings.';
      console.error('Error fetching app settings:', error);
    }
  } finally {
    isLoading.value = false;
  }
};

const handleSetProvider = async () => {
  isSaving.value = true;
  message.value = '';
  isSuccess.value = false;
  try {
    if (!settings.value.default_ai_provider) {
      throw new Error('No AI provider selected.');
    }
    await appSettingsService.setAiProviderAsDefault(settings.value.default_ai_provider);
    isSuccess.value = true;
    message.value = 'Default AI provider updated successfully!';
    // Visually update which provider is the default in the local state
    aiProviders.value.forEach(p => p.is_default = p.id === settings.value.default_ai_provider);
  } catch (error) {
    if (error.response && error.response.status === 401) {
      authStore.logout();
    } else {
      message.value = error.response?.data?.message || 'Failed to update app settings.';
      console.error('Error updating app settings:', error);
    }
  } finally {
    isSaving.value = false;
    setTimeout(() => { message.value = ''; }, 3000); // Clear message after 3 seconds
  }
};

const handleProviderAdded = () => {
  showAddProviderModal.value = false;
  message.value = 'New AI provider added successfully!';
  isSuccess.value = true;
  fetchData(); // Refresh the list of providers
  setTimeout(() => { message.value = ''; }, 3000);
};

const handleProviderUpdated = () => {
  showEditProviderModal.value = false;
  message.value = 'AI provider updated successfully!';
  isSuccess.value = true;
  fetchData(); // Refresh the list of providers
  setTimeout(() => { message.value = ''; }, 3000);
};

onMounted(() => {
  fetchData();
});
</script>

<style scoped>
.provider-label-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem; }
.provider-label-header label { font-weight: bold; margin-bottom: 0; }
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.5rem; }
.form-group { margin-bottom: 1.5rem; }
.form-group label { display: block; margin-bottom: 0.5rem; font-weight: bold; }
.form-group select {
  flex-grow: 1;
  padding: 8px;
  border: 1px solid #ccc;
  border-radius: var(--border-radius);
  font-size: 1rem;
}
.provider-actions { display: flex; align-items: center; gap: 1rem; }
.status-message { margin-top: 1rem; padding: 0.75rem; border-radius: var(--border-radius); }
.status-message.success { background-color: #d4edda; color: #155724; border: 1px solid #c3e6cb; }
.status-message.error { background-color: #f8d7da; color: #721c24; border: 1px solid #f5c6cb; }
.loading-message { text-align: center; margin-top: 2rem; }
.btn-success {
  background-color: #5cb85c;
  border-color: #5cb85c;
}
.btn-secondary {
  background-color: #6c757d;
  border-color: #6c757d;
  color: white;
}
.btn-success:hover { background-color: #4cae4c; }
</style>