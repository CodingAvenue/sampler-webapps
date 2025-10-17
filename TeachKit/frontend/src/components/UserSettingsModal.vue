<template>
  <div class="modal-overlay" @click.self="$emit('close')">
    <div class="modal-content">
      <button class="close-button" @click="$emit('close')">&times;</button>
      <h3>My Settings</h3>

      <form @submit.prevent="handleSave">
        <div class="form-group">
          <label for="username">Username</label>
          <input type="text" id="username" v-model="editableUser.username" required />
        </div>
        <div class="form-group">
          <label for="email">Email</label>
          <input type="email" id="email" v-model="editableUser.email" required />
        </div>
        <div class="form-group">
          <label for="password">New Password</label>
          <input type="password" id="password" v-model="editableUser.password" placeholder="Leave blank to keep current password" />
        </div>

        <p class="warning-message">
          Warning: For your security, you will be logged out after successfully changing your settings.
        </p>

        <p v-if="statusMessage" :class="['status-message', isSuccess ? 'success' : 'error']">{{ statusMessage }}</p>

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
import meService from '@/services/me';
import { useAuthStore } from '@/stores/auth';

const props = defineProps({
  user: {
    type: Object,
    required: true,
  },
});

const emit = defineEmits(['close', 'user-updated']);
const authStore = useAuthStore();

const editableUser = ref({});
const isSaving = ref(false);
const statusMessage = ref('');
const isSuccess = ref(false);

watch(
  () => props.user,
  (newUser) => {
    editableUser.value = { ...newUser, password: '' };
  },
  { immediate: true, deep: true }
);

const handleSave = async () => {
  isSaving.value = true;
  statusMessage.value = '';
  isSuccess.value = false;
  try {
    const payload = {
      username: editableUser.value.username,
      email: editableUser.value.email,
    };
    if (editableUser.value.password) {
      payload.password = editableUser.value.password;
    }

    const updatedUser = await meService.updateMe(payload);
    authStore.setUser(updatedUser); // Update user in the store
    emit('user-updated');
    isSuccess.value = true;
    statusMessage.value = 'Settings updated successfully!';
  } catch (error) {
    statusMessage.value = error.response?.data?.message || 'Failed to update settings. Username or Email may not be unique.';
    console.error('Error updating settings:', error);
  } finally {
    isSaving.value = false;
  }
};
</script>

<style scoped>
/* Reusing styles from other modals for consistency */
.modal-overlay { position: fixed; top: 0; left: 0; width: 100%; height: 100%; background-color: rgba(0, 0, 0, 0.6); display: flex; justify-content: center; align-items: center; z-index: 1000; }
.modal-content { background: var(--color-background); padding: var(--spacing-5); border-radius: var(--border-radius); box-shadow: var(--box-shadow); width: 90%; max-width: 500px; position: relative; }
.close-button { position: absolute; top: var(--spacing-3); right: var(--spacing-3); background: none; border: none; font-size: 1.5rem; cursor: pointer; }
.modal-actions { display: flex; justify-content: flex-end; gap: 1rem; margin-top: 1.5rem; }
.btn-cancel { background-color: transparent; color: var(--color-text); border: 1px solid var(--color-border); }
.btn-cancel:hover { background-color: var(--color-light); }
.form-group { margin-bottom: 1rem; }
.form-group label { display: block; margin-bottom: 0.5rem; }
.form-group input { width: 100%; padding: var(--spacing-2) var(--spacing-3); border: 1px solid var(--color-border); border-radius: var(--border-radius); box-sizing: border-box; }
.status-message { margin-top: 1rem; }
.warning-message { color: #f0ad4e; font-size: 0.9rem; margin-top: 1rem; }
.status-message.error { color: #d9534f; }
.status-message.success { color: #5cb85c; }
</style>