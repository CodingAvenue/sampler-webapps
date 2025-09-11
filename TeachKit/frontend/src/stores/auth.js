import { ref, computed } from 'vue';
import { defineStore } from 'pinia';
import authService from '@/services/auth';
import router from '@/router';

export const useAuthStore = defineStore('auth', () => {
  const user = ref(authService.getCurrentUser());

  const isAuthenticated = computed(() => !!user.value?.access_token);
  const isAdmin = computed(() => !!user.value?.is_admin);

  async function login(username, password) {
    const userData = await authService.login(username, password);
    // authService.login already puts it in localStorage
    user.value = userData;
  }

  function logout() {
    authService.logout(); // this removes from localStorage
    user.value = null;
    // Redirect to login page after logout
    router.push({ name: 'login' });
  }

  function checkToken() {
    // Re-check localStorage to hydrate the store
    user.value = authService.getCurrentUser();
  }

  return { user, isAuthenticated, isAdmin, login, logout, checkToken };
});

