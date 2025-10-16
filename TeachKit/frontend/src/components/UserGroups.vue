<template>
  <div class="groups-section">
    <div class="groups-header">
      <h3>My Groups</h3>
      <div class="groups-actions">
        <RouterLink to="/groups/new" class="btn">New Group</RouterLink>
      </div>
    </div>
    <div v-if="isLoading">
      <p>Loading groups...</p>
    </div>
    <div v-else>
      <p v-if="message" class="status-message">{{ message }}</p>
      <div v-if="groups.length > 0">
        <table>
          <thead>
            <tr>
              <th>Actions</th>
              <th>Group Name</th>
              <th>Group Description</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="group in groups" :key="group.id">
              <td>
                <div class="action-buttons">
                  <button @click="$emit('edit-group', group.id)" class="icon-btn" title="Edit group">
                    <EditIcon />
                  </button>
                  <button @click="$emit('delete-group', group.id)" class="icon-btn delete-icon-btn" title="Delete group">
                    <DeleteIcon />
                  </button>
                </div>
              </td>
              <td>{{ group.name }}</td>
              <td>{{ group.description}}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <p v-else-if="!message">You have no groups yet.</p>
    </div>
  </div>
</template>

<script setup>
import { RouterLink } from 'vue-router';

import EditIcon from '@/components/icons/EditIcon.vue';
import DeleteIcon from '@/components/icons/DeleteIcon.vue';

defineProps({
  groups: {
    type: Array,
    required: true,
  },
  isLoading: {
    type: Boolean,
    required: true,
  },
  message: {
    type: String,
    required: true,
  },
});

defineEmits(['edit-group', 'delete-group']);
</script>

<style scoped>
/* Reusing styles from UserStories.vue for consistency */
.groups-section { margin-top: 2rem; }
.groups-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem; }
.groups-header h3 { margin-bottom: 0; }
table { width: 100%; border-collapse: collapse; margin-top: 1rem; }
th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
th { background-color: #f2f2f2; }
.action-buttons { display: flex; align-items: center; gap: var(--spacing-2); }
.icon-btn { background: none; border: none; cursor: pointer; padding: 5px; color: var(--color-text); transition: color 0.2s; display: flex; align-items: center; }
.icon-btn:hover { color: var(--color-primary); }
.delete-icon-btn { color: #d9534f; }
.delete-icon-btn:hover { color: #c9302c; }
.status-message { color: #d9534f; margin-top: 1rem; }
</style>