<template>
  <div class="container">
    <!-- Page Header -->
    <div class="page-header">
      <h2>{{ isEditMode ? 'Edit Group' : 'Create New Group' }}</h2>
      <RouterLink to="/profile" class="btn">Back to Profile</RouterLink>
    </div>

    <div v-if="isLoading">
      <p>Loading...</p>
    </div>
    <div v-else-if="message" class="status-message">{{ message }}</div>
    <form v-else @submit.prevent="handleSave">

      <!-- Group Details Form -->
      <div class="form-group">
        <label for="group-name">Group Name</label>
        <input type="text" id="group-name" v-model="group.name" required />
      </div>

      <div class="form-group">
        <label for="group-description">Group Description</label>
        <textarea id="group-description" v-model="group.description" rows="4"></textarea>
      </div>

      <!-- Member Management Section -->
      <div class="form-group">
        <div class="members-header">
          <h3>Manage Members</h3>
          <button type="button" @click="showCreateUserModal = true" class="btn">Add User</button>
        </div>
        <div v-if="isLoadingUsers">
          <p>Loading users...</p>
        </div>
        <div v-else-if="allExplorers.length > 0" class="user-list">
          <div v-for="explorer in allExplorers" :key="explorer.id" class="user-item">
            <div class="user-info">
              <input
                type="checkbox"
                :id="`user-${explorer.id}`"
                :value="explorer.id"
                v-model="group.member_ids"
              />
              <label :for="`user-${explorer.id}`">{{ explorer.username }} ({{ explorer.email }})</label>
            </div>
            <div class="user-actions">
              <button type="button" @click="handleEditUser(explorer)" class="btn btn-sm">Edit</button>
              <button type="button" @click="handleDeleteUser(explorer)" class="btn btn-danger btn-sm">Delete</button>
            </div>
          </div>
        </div>
        <p v-else>No explorer users available to add to the group.</p>
      </div>

      <!-- Form Actions -->
      <div class="form-actions">
        <button type="submit" class="btn btn-primary" :disabled="isSaving">
          {{ isSaving ? 'Saving...' : 'Save Group' }}
        </button>
      </div>
    </form>

    <!-- Create User Modal -->
    <UserCreateModal
      v-if="showCreateUserModal"
      @close="showCreateUserModal = false"
      @user-created="handleUserCreated"
    />

    <UserEditModal
      v-if="showEditUserModal && editingUser"
      :user="editingUser"
      @close="showEditUserModal = false"
      @user-updated="handleUserUpdated"
    />
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue';
import { useRoute, useRouter, RouterLink } from 'vue-router';
import groupsService from '@/services/groups';
import usersService from '@/services/users';
import { useAuthStore } from '@/stores/auth';
import UserCreateModal from '@/components/UserCreateModal.vue';
import UserEditModal from '@/components/UserEditModal.vue';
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
const showCreateUserModal = ref(false);
const showEditUserModal = ref(false);
const editingUser = ref(null);

const isEditMode = computed(() => !!route.params.id);

onMounted(async () => {
  await fetchExplorers();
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

const fetchExplorers = async () => {
  isLoadingUsers.value = true;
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
};

const handleUserCreated = () => {
  showCreateUserModal.value = false;
  message.value = 'User created successfully. You can now add them to the group.';
  fetchExplorers(); // Refresh the list of explorers
  setTimeout(() => {
    if (message.value === 'User created successfully. You can now add them to the group.') {
      message.value = '';
    }
  }, 3000);
};

const handleEditUser = (user) => {
  editingUser.value = user;
  showEditUserModal.value = true;
};

const handleUserUpdated = () => {
  showEditUserModal.value = false;
  editingUser.value = null;
  message.value = 'User updated successfully.';
  fetchExplorers(); // Refresh the list of explorers
  setTimeout(() => {
    if (message.value === 'User updated successfully.') {
      message.value = '';
    }
  }, 3000);
};

const handleDeleteUser = async (user) => {
  if (confirm(`Are you sure you want to permanently delete the user "${user.username}"? This action cannot be undone.`)) {
    try {
      await usersService.deleteUser(user.id);
      // If the deleted user was selected, remove them from the group members
      const memberIndex = group.value.member_ids.indexOf(user.id);
      if (memberIndex > -1) {
        group.value.member_ids.splice(memberIndex, 1);
      }
      message.value = 'User deleted successfully.';
      fetchExplorers(); // Refresh the list of explorers
    } catch (error) {
      message.value = 'Failed to delete user.';
      console.error('Error deleting user:', error);
    } finally {
      setTimeout(() => { message.value = ''; }, 3000);
    }
  }
};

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
.form-group input[type="text"],
.form-group textarea {
  width: 100%;
  padding: 8px;
  border: 1px solid #ccc;
  border-radius: var(--border-radius);
  font-size: 1rem;
}
.members-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.75rem;
}
.members-header h3 {
  margin: 0;
}
.form-group label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: bold;
}
.user-list {
  max-height: 300px;
  overflow-y: auto;
  border: 1px solid #ddd;
  padding: 1rem;
  border-radius: var(--border-radius);
}
.user-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 0.5rem;
}
.user-info {
  display: flex;
  align-items: center;
}
.user-info input {
  margin-right: 0.75rem;
}
.user-actions {
  display: flex;
  gap: 0.75rem;
}
/* Smaller button variant */
.btn-sm {
  font-size: 0.8rem;
  padding: 4px 8px;
}
.btn-danger {
  background-color: var(--color-danger);
  border-color: var(--color-danger);
  color: white;
}
.form-actions {
  margin-top: 2rem;
}
.status-message {
  color: #d9534f;
  margin-bottom: 1rem;
}
</style>