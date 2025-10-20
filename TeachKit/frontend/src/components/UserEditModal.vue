<template>
  <div class="modal-overlay" @click.self="$emit('close')">
    <div class="modal-content">
      <button class="close-button" @click="$emit('close')">&times;</button>
      <h3>Edit User: {{ editableUser.username }}</h3>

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
          <label for="password">Password</label>
          <input type="password" id="password" v-model="editableUser.password" placeholder="Leave blank to keep current password" />
        </div>
        <div v-if="authUser?.role !== 'creator' && editableUser.role !== 'administrator'" class="form-group">
          <label for="role">Role</label>
          <select id="role" v-model="editableUser.role">
            <option value="explorer">Explorer</option>
            <option value="creator">Creator</option>
          </select>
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
import usersService from '@/services/users';
import { useAuthStore } from '@/stores/auth';
import { storeToRefs } from 'pinia';

const { user: authUser } = storeToRefs(useAuthStore());

const props = defineProps({
  user: {
    type: Object,
    required: true,
  },
});

const emit = defineEmits(['close', 'user-updated']);

const editableUser = ref({});
const isSaving = ref(false);
const errorMessage = ref('');

// When the user prop changes, update the local editableUser state.
watch(
  () => props.user,
  (newUser) => {
    // Create a copy to avoid mutating the prop directly
    editableUser.value = { ...newUser, password: '' };
  },
  { immediate: true }
);

const handleSave = async () => {
  isSaving.value = true;
  errorMessage.value = '';
  try {
    const payload = {
      username: editableUser.value.username,
      email: editableUser.value.email,
      role: editableUser.value.role,
    };
    if (editableUser.value.password) {
      payload.password = editableUser.value.password;
    }
    await usersService.updateUser(editableUser.value.id, payload);
    emit('user-updated');
  } catch (error) {
    errorMessage.value = error.response?.data?.message || 'Failed to update user. Please try again.';
    console.error('Error updating user:', error);
  } finally {
    isSaving.value = false;
  }
};
</script>

<style scoped>
/* Reusing styles from UserCreateModal */
.modal-overlay {
  position: fixed; top: 0; left: 0; width: 100%; height: 100%;
  background-color: rgba(0, 0, 0, 0.6);
  display: flex; justify-content: center; align-items: center; z-index: 1000;
}
.modal-content {
  background: var(--color-background); padding: var(--spacing-5);
  border-radius: var(--border-radius); box-shadow: var(--box-shadow);
  width: 90%; max-width: 500px; position: relative;
}
.close-button {
  position: absolute; top: var(--spacing-3); right: var(--spacing-3);
  background: none; border: none; font-size: 1.5rem; cursor: pointer;
}
.modal-actions {
  display: flex; justify-content: flex-end; gap: 1rem; margin-top: 1.5rem;
}
.btn-cancel {
  background-color: transparent; color: var(--color-text);
  border: 1px solid var(--color-border);
}
.btn-cancel:hover { background-color: var(--color-light); }
select, .form-group input {
  width: 100%; padding: var(--spacing-2) var(--spacing-3);
  border: 1px solid var(--color-border); border-radius: var(--border-radius);
  box-sizing: border-box;
}
select { background-color: #fff; }
.status-message { color: #d9534f; margin-top: 1rem; }
.form-group { margin-bottom: 1rem; }
.form-group label { display: block; margin-bottom: 0.5rem; }
</style>