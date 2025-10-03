import { ref, computed } from 'vue';
import { defineStore } from 'pinia';
import authService from '@/services/auth';
import router from '@/router';

export const useAuthStore = defineStore('auth', () => {
  const user = ref(authService.getCurrentUser());

  const isAuthenticated = computed(() => !!user.value?.access_token);
  const isAdmin = computed(() => user.value?.role === 'administrator');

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

  async function checkToken() {
    // On app load, re-validate the token and fetch fresh user data
    user.value = await authService.revalidateUser();
  }

  return { user, isAuthenticated, isAdmin, login, logout, checkToken };
});
