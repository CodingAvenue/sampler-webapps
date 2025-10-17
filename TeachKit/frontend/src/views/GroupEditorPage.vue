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
        <label for="group-description">Group Description</label>
        <textarea id="group-description" v-model="group.description" rows="4"></textarea>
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
import { useAuthStore } from '@/stores/auth';
import { storeToRefs } from 'pinia';

const route = useRoute();
const router = useRouter();
const authStore = useAuthStore();
const { user: authUser } = storeToRefs(authStore);

const group = ref({
  name: '',
  description: '',
  member_ids: [],
});
const originalMemberIds = ref([]);
const allExplorers = ref([]);
const isLoading = ref(true);
const isLoadingUsers = ref(true);
const isSaving = ref(false);
const message = ref('');

const isEditMode = computed(() => !!route.params.id);

onMounted(async () => {
  // Fetch all potential members (explorers)
  try {
    if (authUser.value?.role === 'creator') {
      allExplorers.value = await usersService.getMyCreatedExplorers();
    } else {
      allExplorers.value = await usersService.getExplorers();
    }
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
      // Fetch group details and members in parallel
      const [groupData, groupMembers] = await Promise.all([
        groupsService.getGroup(groupId),
        groupsService.getGroupUsers(groupId)
      ]);
      group.value.name = groupData.name;
      group.value.description = groupData.description || '';
      group.value.member_ids = groupMembers.map(member => member.id);
      // Store the original members to compare on save
      originalMemberIds.value = [...group.value.member_ids];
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
    description: group.value.description,
  };

  try {
    let groupId;
    if (isEditMode.value) {
      groupId = route.params.id;
      // 1. Update group details
      await groupsService.updateGroup(groupId, payload);

      // 2. Determine which users to add and remove
      const newMemberIds = new Set(group.value.member_ids);
      const oldMemberIds = new Set(originalMemberIds.value);

      const membersToAdd = [...newMemberIds].filter(id => !oldMemberIds.has(id));
      const membersToRemove = [...oldMemberIds].filter(id => !newMemberIds.has(id));

      const promises = [];
      if (membersToAdd.length > 0) {
        promises.push(groupsService.addUsersToGroup(groupId, membersToAdd));
      }
      if (membersToRemove.length > 0) {
        promises.push(groupsService.removeUsersFromGroup(groupId, membersToRemove));
      }
      await Promise.all(promises);
    } else {
      // 1. Create the group to get its ID
      const newGroup = await groupsService.createGroup(payload);
      groupId = newGroup.id;

      // 2. Add all selected members to the new group
      if (group.value.member_ids.length > 0) {
        await groupsService.addUsersToGroup(groupId, group.value.member_ids);
      }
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
.form-group input[type="text"],
.form-group textarea {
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