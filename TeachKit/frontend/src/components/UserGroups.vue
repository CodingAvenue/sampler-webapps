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
              <th>Member Count</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="group in groups" :key="group.id">
              <td>
                <div class="action-buttons">
                  <button @click="$emit('edit-group', group.id)" class="icon-btn" title="Edit group">
                    <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 3a2.828 2.828 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5L17 3z"></path></svg>
                  </button>
                  <button @click="$emit('delete-group', group.id)" class="icon-btn delete-icon-btn" title="Delete group">
                    <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path><line x1="10" y1="11" x2="10" y2="17"></line><line x1="14" y1="11" x2="14" y2="17"></line></svg>
                  </button>
                </div>
              </td>
              <td>{{ group.name }}</td>
              <td>{{ group.member_count }}</td>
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