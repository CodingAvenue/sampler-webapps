<script setup>
import { ref, onMounted } from 'vue';
import usersService from '@/services/users';
import { useAuthStore } from '@/stores/auth';

const authStore = useAuthStore();
const users = ref([]);
const message = ref('');

const fetchUsers = async () => {
  message.value = 'Fetching users...';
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
</script>

<template>
  <div class="container">
    <h2>User Management</h2>

    <div v-if="users.length">
      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Username</th>
            <th>Email</th>
            <th>Is Admin</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="user in users" :key="user.id">
            <td>{{ user.id }}</td>
            <td>{{ user.username }}</td>
            <td>{{ user.email }}</td>
            <td>{{ user.is_admin ? 'Yes' : 'No' }}</td>
          </tr>
        </tbody>
      </table>
    </div>
    
    <p v-if="message" class="status-message">{{ message }}</p>
  </div>
</template>

<style scoped></style>
