<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import ReadabilitySamplerModal from '@/components/ReadabilitySamplerModal.vue';

const authStore = useAuthStore();
const router = useRouter();
const username = ref('');
const password = ref('');
const message = ref('');
const showSamplerModal = ref(false);

const handleLogin = async () => {
  try {
    await authStore.login(username.value, password.value);
    message.value = 'Login successful!';
    router.push({ name: 'home' });
  } catch (error) {
    message.value = 'Login failed. Please check your credentials.';
  }
};
</script>

<template>
  <div class="login-page">
    <div class="login-container">
      <div class="image-pane">
        <img src="@/assets/TeachKit.png" alt="TeachKit branding" />
      </div>
      <div class="form-pane">
        <button @click="showSamplerModal = true" class="readabilty-sampler-button">Try the Readability Tester</button>
        <h2>Login</h2>
        <form @submit.prevent="handleLogin">
          <div class="form-group">
            <label for="username">Username:</label>
            <input type="text" id="username" v-model="username" required />
          </div>
          <div class="form-group">
            <label for="password">Password:</label>
            <input type="password" id="password" v-model="password" required />
          </div>
          <button type="submit">Login</button>
        </form>
        <p v-if="message">{{ message }}</p>
      </div>
    </div>
    <ReadabilitySamplerModal v-if="showSamplerModal" @close="showSamplerModal = false" />
  </div>
</template>

<style scoped>
.login-page {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  display: flex;
  justify-content: center;
  align-items: center;
  background-color: var(--color-light);
}

.login-container {
  display: flex;
  height: 90%;
  width: 80%;
  background: var(--color-background);
  border-radius: var(--border-radius);
  box-shadow: var(--box-shadow);
  overflow: hidden;
}

.image-pane {
  flex: 1.8;
  display: flex;
  justify-content: center;
  align-items: center;
}

.image-pane img {
  max-width: 100%;
  max-height: 100%;
  object-fit: contain;
}

.form-pane {
  flex: 1;
  padding: 2rem;
  display: flex;
  flex-direction: column;
  justify-content: center;
  position: relative;
}

button {
  width: 100%;
}

.readabilty-sampler-button {
  position: absolute;
  top: 2rem;
  right: 2rem;
  width: auto;
  background: transparent;
  color: var(--color-primary);
  border: 1px solid var(--color-primary);
  padding: 0.5rem 1rem;
  font-weight: 600;
  font-size: 1rem;
  cursor: pointer;
  transition: all 0.2s ease-in-out;
}

.readabilty-sampler-button:hover {
  background: var(--color-primary);
  color: var(--color-background);
}
</style>
