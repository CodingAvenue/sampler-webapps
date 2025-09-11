<script setup>
import { RouterLink, RouterView } from 'vue-router'
import { onMounted } from 'vue';
import { useAuthStore } from '@/stores/auth';

const authStore = useAuthStore();

onMounted(() => {
  // Check for an existing token on app load
  authStore.checkToken();
});
</script>

<template>
  <header v-if="authStore.isAuthenticated">
    <div class="wrapper">
      <RouterLink to="/" class="logo">TeachKit</RouterLink>
      <nav>
        <RouterLink to="/">Readability Tester</RouterLink>
        <RouterLink v-if="authStore.isAdmin" to="/users">User Management</RouterLink>
      </nav>
      <div class="actions">
        <button @click="authStore.logout" class="logout">Logout</button>
      </div>
    </div>
  </header>

  <RouterView />
</template>

<style scoped>
header {
  background-color: var(--color-background);
  padding: var(--spacing-4);
  border-radius: var(--border-radius);
  box-shadow: var(--box-shadow);
  margin-bottom: var(--spacing-5);
}

.wrapper {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.logo {
  font-size: 1.5rem;
  font-weight: 700;
  color: var(--color-dark);
  text-decoration: none;
}

nav {
  display: flex;
  gap: var(--spacing-4);
  font-size: 1rem;
}

nav a.router-link-exact-active {
  color: var(--color-primary);
  font-weight: 600;
}

nav a {
  color: var(--color-text);
  transition: color 0.2s;
}

nav a:hover {
  color: var(--color-primary);
}

.actions {
  display: flex;
  align-items: center;
  gap: var(--spacing-3);
}

.login-link {
  font-weight: 600;
}
</style>
