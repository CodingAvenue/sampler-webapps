<script setup>
import { RouterLink, RouterView } from 'vue-router'
import { onMounted, ref } from 'vue';
import { storeToRefs } from 'pinia';
import { useAuthStore } from '@/stores/auth';
import UserSettingsModal from '@/components/UserSettingsModal.vue';

const authStore = useAuthStore();
const { user } = storeToRefs(authStore);
const isMenuOpen = ref(false);

onMounted(() => {
  // Check for an existing token on app load
  authStore.checkToken();
});

const handleLogout = () => {
  authStore.logout();
  isMenuOpen.value = false;
};

const showSettingsModal = ref(false);
const handleSettingsUpdated = () => {
  // Log user out after a short delay to allow them to see the success message.
  setTimeout(() => {
    showSettingsModal.value = false;
    authStore.logout();
  }, 1500);
};
</script>

<template>
  <header v-if="authStore.isAuthenticated">
    <div class="wrapper">
      <RouterLink to="/" class="logo">TeachKit</RouterLink>
      <div class="nav-actions">
        <nav>
          <RouterLink to="/profile">Profile</RouterLink>
          <a href="#" @click.prevent="showSettingsModal = true">Settings</a>
          <RouterLink v-if="authStore.isAdmin" to="/users">User Management</RouterLink>
          <button @click="handleLogout" class="logout">Logout</button>
        </nav>
        <button @click="isMenuOpen = !isMenuOpen" class="burger-menu" aria-label="Toggle menu">
          <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="3" y1="12" x2="21" y2="12"></line><line x1="3" y1="6" x2="21" y2="6"></line><line x1="3" y1="18" x2="21" y2="18"></line></svg>
        </button>
        <div v-if="isMenuOpen" class="dropdown-menu" @mouseleave="isMenuOpen = false">
          <nav>
            <a href="#" @click.prevent="showSettingsModal = true; isMenuOpen = false">Settings</a>
            <RouterLink to="/profile" @click="isMenuOpen = false">Profile</RouterLink>
          </nav>
          <hr />
          <button @click="handleLogout" class="logout">Logout</button>
        </div>
      </div>
    </div>
  </header>

  <RouterView />

  <UserSettingsModal
    v-if="showSettingsModal && user"
    :user="user"
    @close="showSettingsModal = false"
    @user-updated="handleSettingsUpdated"
  />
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
  display: none;
  gap: var(--spacing-4);
  font-size: 1rem;
}
.nav-actions nav {
  display: none;
  align-items: center;
  gap: var(--spacing-4);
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

.nav-actions {
  display: flex;
  align-items: center;
  gap: var(--spacing-4);
  position: relative;
}

.burger-menu {
  background: none;
  border: none;
  cursor: pointer;
  padding: 0;
  display: flex;
}

.burger-menu svg {
  color: var(--color-text);
  transition: color 0.2s;
}

.burger-menu:hover svg {
  color: var(--color-primary);
}

.dropdown-menu {
  position: absolute;
  top: calc(100% + var(--spacing-2));
  right: 0;
  background-color: var(--color-background);
  border-radius: var(--border-radius);
  box-shadow: var(--box-shadow);
  padding: var(--spacing-3);
  z-index: 10;
  min-width: 200px;
  display: flex;
  flex-direction: column;
  gap: var(--spacing-3);
}

.dropdown-menu nav {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-3);
}

.dropdown-menu .logout {
  background-color: var(--color-danger);
  color: white;
  cursor: pointer;
  font-size: 1rem;
  padding: var(--spacing-2) var(--spacing-3);
  width: 100%;
  text-align: left;
  transition: color 0.2s;
  border-radius: var(--border-radius);
  border: none;
}

.dropdown-menu .logout:hover {
  background-color: var(--color-danger-hover);
}

@media (min-width: 768px) {
  nav {
    display: flex;
  }

  .nav-actions nav {
    display: flex;
  }

  .burger-menu {
    display: none;
  }

  .dropdown-menu {
    display: none;
  }

  .nav-actions .logout {
    background-color: var(--color-danger);
    padding: var(--spacing-2) var(--spacing-3);
  }
}
</style>
