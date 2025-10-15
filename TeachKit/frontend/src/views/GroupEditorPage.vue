<template>
  <div class="container">
    <div class="page-header">
      <h2>{{ isEditMode ? 'Edit Group' : 'Create New Group' }}</h2>
      <RouterLink to="/profile" class="btn">Back to Profile</RouterLink>
    </div>

    <div v-if="isLoading">
      <p>Loading...</p>
    </div>
    <div v-else-if="message" class="status-message">{{ message }}</div>
    <form v-else @submit.prevent="handleSave">
      <div class="form-group">
        <label for="group-name">Group Name</label>
        <input type="text" id="group-name" v-model="group.name" required />
      </div>

      <div class="form-group">
        <h3>Manage Members</h3>
        <div v-if="isLoadingUsers">
          <p>Loading users...</p>
        </div>
        <div v-else-if="allExplorers.length > 0" class="user-list">
          <div v-for="explorer in allExplorers" :key="explorer.id" class="user-checkbox-item">
            <input
              type="checkbox"
              :id="`user-${explorer.id}`"
              :value="explorer.id"
              v-model="group.member_ids"
            />
            <label :for="`user-${explorer.id}`">{{ explorer.username }} ({{ explorer.email }})</label>
          </div>
        </div>
        <p v-else>No explorer users available to add to the group.</p>
      </div>

      <div class="form-actions">
        <button type="submit" class="btn btn-primary" :disabled="isSaving">
          {{ isSaving ? 'Saving...' : 'Save Group' }}
        </button>
      </div>
    </form>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue';
import { useRoute, useRouter, RouterLink } from 'vue-router';
import groupsService from '@/services/groups';
import usersService from '@/services/users';

const route = useRoute();
const router = useRouter();

const group = ref({
  name: '',
  member_ids: [],
});
const allExplorers = ref([]);
const isLoading = ref(true);
const isLoadingUsers = ref(true);
const isSaving = ref(false);
const message = ref('');

const isEditMode = computed(() => !!route.params.id);

onMounted(async () => {
  // Fetch all potential members (explorers)
  try {
    allExplorers.value = await usersService.getExplorers();
  } catch (error) {
    message.value = 'Failed to load users.';
    console.error('Error fetching explorers:', error);
  } finally {
    isLoadingUsers.value = false;
  }

  // If in edit mode, fetch the group's current data
  if (isEditMode.value) {
    try {
      const groupId = route.params.id;
      const existingGroup = await groupsService.getGroup(groupId);
      group.value.name = existingGroup.name;
      // The API is expected to return a list of member objects
      group.value.member_ids = existingGroup.members.map(member => member.id);
    } catch (error) {
      message.value = 'Failed to load group data.';
      console.error('Error fetching group:', error);
    }
  }
  isLoading.value = false;
});

const handleSave = async () => {
  isSaving.value = true;
  message.value = '';

  const payload = {
    name: group.value.name,
    member_ids: group.value.member_ids,
  };

  try {
    if (isEditMode.value) {
      await groupsService.updateGroup(route.params.id, payload);
    } else {
      await groupsService.createGroup(payload);
    }
    router.push('/profile');
  } catch (error) {
    message.value = `Failed to ${isEditMode.value ? 'update' : 'create'} group.`;
    console.error('Error saving group:', error);
  } finally {
    isSaving.value = false;
  }
};
</script>

<style scoped>
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.5rem; }
.form-group { margin-bottom: 1.5rem; }
.form-group label { display: block; margin-bottom: 0.5rem; font-weight: bold; }
.form-group input[type="text"] {
  width: 100%;
  padding: 8px;
  border: 1px solid #ccc;
  border-radius: var(--border-radius);
  font-size: 1rem;
}
.user-list {
  max-height: 300px;
  overflow-y: auto;
  border: 1px solid #ddd;
  padding: 1rem;
  border-radius: var(--border-radius);
}
.user-checkbox-item {
  display: flex;
  align-items: center;
  margin-bottom: 0.5rem;
}
.user-checkbox-item input {
  margin-right: 0.75rem;
}
.form-actions {
  margin-top: 2rem;
}
.status-message {
  color: #d9534f;
  margin-bottom: 1rem;
}
</style>