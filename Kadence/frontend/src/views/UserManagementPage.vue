<script setup>
import { ref, onMounted } from 'vue';
import usersService from '@/services/users';
import { useAuthStore } from '@/stores/auth';
import UserCreateModal from '@/components/UserCreateModal.vue';
import UserEditModal from '@/components/UserEditModal.vue';

const authStore = useAuthStore();
const users = ref([]);
const message = ref('');
const showCreateModal = ref(false);
const showEditModal = ref(false);
const editingUser = ref(null);

const fetchUsers = async () => {
  message.value = ''; // Clear message on fetch
  try {
    const fetchedUsers = await usersService.getAllUsers();
    users.value = fetchedUsers;
    message.value = 'Users fetched successfully.';
  } catch (error) {
    if (error.response && error.response.status === 401) {
      authStore.logout();
    } else {
      message.value = 'Failed to fetch users. Access denied or server error.';
    }
  }
};

onMounted(() => {
  fetchUsers();
});

const handleUserCreated = () => {
  showCreateModal.value = false;
  fetchUsers();
  message.value = 'User created successfully.';
  setTimeout(() => {
    if (message.value === 'User created successfully.') {
      message.value = '';
    }
  }, 3000);
};

const handleEditClick = (user) => {
  editingUser.value = user;
  showEditModal.value = true;
};

const handleUserUpdated = () => {
  showEditModal.value = false;
  editingUser.value = null;
  fetchUsers();
  message.value = 'User updated successfully.';
  setTimeout(() => {
    if (message.value === 'User updated successfully.') {
      message.value = '';
    }
  }, 3000);
};

const handleDeleteUser = async (userId) => {
  const userToDelete = users.value.find(u => u.id === userId);
  if (!userToDelete) return;

  // A serious confirmation prompt
  const confirmation = confirm(
    `DANGER: You are about to permanently delete the user "${userToDelete.username}". This action is irreversible. Are you sure you want to proceed?`
  );

  if (confirmation) {
    try {
      // This assumes a `deleteUser` method exists in your `usersService`
      // that sends a DELETE request to `/api/users/{user_id}`.
      await usersService.deleteUser(userId);
      users.value = users.value.filter((user) => user.id !== userId);
      message.value = 'User deleted successfully.';
    } catch (error) {
      console.error('Error deleting user:', error);
      message.value = error.response?.data?.message || 'Failed to delete user.';
    }
  }
};
</script>

<template>
  <div class="container">
    <div class="header-container">
      <h2>User Management</h2>
      <div class="header-actions">
        <button @click="showCreateModal = true" class="btn">Create User</button>
      </div>
    </div>

    <div v-if="users.length">
      <table>
        <thead>
          <tr>
            <th>Actions</th>
            <th>ID</th>
            <th>Username</th>
            <th>Email</th>
            <th>Is Admin</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="user in users" :key="user.id">
            <td>
              <div class="action-buttons">
                <!-- TODO: Implement edit functionality -->
                <button v-if="user.role !== 'administrator' || user.id === authStore.user.id" @click="handleEditClick(user)" class="icon-btn" title="Edit user">
                  <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 3a2.828 2.828 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5L17 3z"></path></svg>
                </button>
                <!-- TODO: Implement delete functionality -->
                <button v-if="user.role !== 'administrator'" @click="handleDeleteUser(user.id)" class="icon-btn delete-icon-btn" title="Delete user">
                  <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path><line x1="10" y1="11" x2="10" y2="17"></line><line x1="14" y1="11" x2="14" y2="17"></line></svg>
                </button>
              </div>
            </td>
            <td>{{ user.id }}</td>
            <td>{{ user.username }}</td>
            <td>{{ user.email }}</td>
            <td>{{ user.role === 'administrator' ? 'Yes' : 'No' }}</td>
          </tr>
        </tbody>
      </table>
    </div>
    
    <p v-if="message" class="status-message" :class="{ 'success': message.includes('success') }">{{ message }}</p>

    <UserCreateModal 
      v-if="showCreateModal" 
      @close="showCreateModal = false"
      @user-created="handleUserCreated"
    />

    <UserEditModal
      v-if="showEditModal && editingUser"
      :user="editingUser"
      @close="showEditModal = false"
      @user-updated="handleUserUpdated"
    />
  </div>
</template>

<style scoped>
.success { color: #5cb85c; }
.header-container {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.header-container h2 {
  margin-bottom: 0;
}

.status-message { color: #d9534f; margin-top: 1rem; }

.action-buttons {
  display: flex;
  align-items: center;
  gap: var(--spacing-2);
}

.icon-btn {
  background: none;
  border: none;
  cursor: pointer;
  padding: 5px;
  color: var(--color-text);
  transition: color 0.2s;
  display: flex;
  align-items: center;
}

.icon-btn:hover {
  color: var(--color-primary);
}

.delete-icon-btn {
  color: var(--color-danger);
}

.delete-icon-btn:hover {
  color: var(--color-danger-hover);
}

/* Align the first column to the center for the icons */
td:first-child, th:first-child {
  text-align: center;
  width: 120px;
}
</style>
