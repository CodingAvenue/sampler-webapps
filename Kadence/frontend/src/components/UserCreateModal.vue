<template>
  <div class="modal-overlay" @click.self="$emit('close')">
    <div class="modal-content">
      <button class="close-button" @click="$emit('close')">&times;</button>
      <h3>Create New User</h3>

      <form @submit.prevent="handleSave">
        <div class="form-group">
          <label for="username">Username</label>
          <input type="text" id="username" v-model="newUser.username" required />
        </div>
        <div class="form-group">
          <label for="email">Email</label>
          <input type="email" id="email" v-model="newUser.email" required />
        </div>
        <div class="form-group">
          <label for="password">Password</label>
          <input type="password" id="password" v-model="newUser.password" required />
        </div>
        <div v-if="authUser?.role !== 'creator'" class="form-group">
          <label for="role">Role</label>
          <select id="role" v-model="newUser.role">
            <option value="explorer">Explorer</option>
            <option value="creator">Creator</option>
            <option value="administrator">Administrator</option>
          </select>
        </div>

        <p v-if="errorMessage" class="status-message">{{ errorMessage }}</p>

        <div class="modal-actions">
          <button type="button" class="btn-cancel" @click="$emit('close')">Cancel</button>
          <button type="submit" class="btn" :disabled="isSaving">
            {{ isSaving ? 'Saving...' : 'Save' }}
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import usersService from '@/services/users';
import { useAuthStore } from '@/stores/auth';
import { storeToRefs } from 'pinia';

const emit = defineEmits(['close', 'user-created']);
const authStore = useAuthStore();
const { user: authUser } = storeToRefs(authStore);

const newUser = ref({
  username: '',
  email: '',
  password: '',
  role: 'explorer',
});
const isSaving = ref(false);
const errorMessage = ref('');

const handleSave = async () => {
  isSaving.value = true;
  errorMessage.value = '';
  try {
    // NOTE: This assumes a `createUser` method exists in your `usersService`.
    // You will need to implement this method in `services/users.js`.
    await usersService.createUser(newUser.value);
    emit('user-created');
  } catch (error) {
    errorMessage.value = error.response?.data?.message || 'Failed to create user. Please try again.';
    console.error('Error creating user:', error);
  } finally {
    isSaving.value = false;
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
  max-width: 500px;
  position: relative;
}

.close-button {
  position: absolute;
  top: var(--spacing-3);
  right: var(--spacing-3);
  background: none;
  border: none;
  font-size: 1.5rem;
  cursor: pointer;
}

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 1rem;
  margin-top: 1.5rem;
}

.btn-cancel {
  background-color: transparent;
  color: var(--color-text);
  border: 1px solid var(--color-border);
}
.btn-cancel:hover {
  background-color: var(--color-light);
}

select {
  width: 100%;
  padding: var(--spacing-2) var(--spacing-3);
  border: 1px solid var(--color-border);
  border-radius: var(--border-radius);
  background-color: #fff;
}

.form-group input {
  width: 100%;
  padding: var(--spacing-2) var(--spacing-3);
  border: 1px solid var(--color-border);
  border-radius: var(--border-radius);
  box-sizing: border-box;
}
</style>