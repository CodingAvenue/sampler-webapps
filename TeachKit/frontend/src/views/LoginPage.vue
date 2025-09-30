<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import ReadabilitySamplerModal from '@/components/ReadabilitySamplerModal.vue';
import AiSamplerModal from '@/components/AiSamplerModal.vue';

const authStore = useAuthStore();
const router = useRouter();
const username = ref('');
const password = ref('');
const message = ref('');
const showSamplerModal = ref(false);
const showAiSamplerModal = ref(false);

const handleLogin = async () => {
  try {
    await authStore.login(username.value, password.value);
    message.value = 'Login successful!';
    router.push({ name: 'profile' });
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
        <div class="sampler-buttons">
          <button @click="showAiSamplerModal = true" class="sampler-button">Try the Question Generator</button>
          <button @click="showSamplerModal = true" class="sampler-button">Try the Readability Tester</button>
        </div>
        <p v-if="message">{{ message }}</p>
      </div>
    </div>
    <ReadabilitySamplerModal v-if="showSamplerModal" @close="showSamplerModal = false" />
    <AiSamplerModal v-if="showAiSamplerModal" @close="showAiSamplerModal = false" />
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

.sampler-buttons {
  display: flex;
  gap: 1rem;
  margin-top: 1.5rem;
  justify-content: center;
}

.sampler-button {
  width: auto;
  background: transparent;
  color: var(--color-primary);
  border: 1px solid var(--color-primary);
  padding: 0.5rem 1rem;
  font-weight: 600;
  font-size: 0.9rem;
  cursor: pointer;
  transition: all 0.2s ease-in-out;
}

.sampler-button:hover {
  background: var(--color-primary);
  color: var(--color-background);
}

@media (max-width: 768px) {
  .login-container {
    flex-direction: column;
    width: 90%;
    height: auto;
    max-height: 90%;
    overflow-y: auto;
  }

  .image-pane {
    flex: 1;
    padding: 2rem 1rem 1rem;
  }

  .form-pane {
    flex: 1;
    justify-content: flex-start;
  }

  .sampler-buttons {
    position: static;
    flex-direction: column;
    width: 100%;
    margin-bottom: 2rem;
  }
}
</style>
