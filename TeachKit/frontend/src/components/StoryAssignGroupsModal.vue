<template>
  <div class="modal-overlay" @click.self="$emit('close')">
    <div class="modal-content">
      <button class="close-button" @click="$emit('close')">&times;</button>
      <h3>Assign Groups for "{{ story.text_content.substring(0, 30) }}..."</h3>

      <div v-if="isLoading" class="loading-state">
        <p>Loading groups...</p>
      </div>
      <form v-else @submit.prevent="handleSave">
        <p v-if="errorMessage" class="status-message">{{ errorMessage }}</p>

        <div v-if="allGroups.length > 0" class="group-list">
          <div v-for="group in allGroups" :key="group.id" class="group-checkbox-item">
            <input
              type="checkbox"
              :id="`group-${group.id}`"
              :value="group.id"
              v-model="selectedGroupIds"
            />
            <label :for="`group-${group.id}`">{{ group.name }}</label>
          </div>
        </div>
        <p v-else>You have no groups to assign. You can create groups from your profile page.</p>

        <div class="modal-actions">
          <button type="button" class="btn-cancel" @click="$emit('close')">Cancel</button>
          <button type="submit" class="btn" :disabled="isSaving || allGroups.length === 0">
            {{ isSaving ? 'Saving...' : 'Save Assignments' }}
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import groupsService from '@/services/groups';
import meService from '@/services/me';

const props = defineProps({
  story: {
    type: Object,
    required: true,
  },
});

const emit = defineEmits(['close', 'groups-updated']);

const allGroups = ref([]);
const selectedGroupIds = ref([]);
const isLoading = ref(true);
const isSaving = ref(false);
const errorMessage = ref('');

onMounted(async () => {
  try {
    // Fetch all groups the user can assign to
    allGroups.value = await groupsService.getMyGroups();

    // Pre-select groups already assigned to the story
    if (props.story.groups && props.story.groups.length > 0) {
      selectedGroupIds.value = props.story.groups.map(g => g.id);
    }
  } catch (error) {
    errorMessage.value = 'Failed to load groups.';
    console.error('Error fetching groups:', error);
  } finally {
    isLoading.value = false;
  }
});

const handleSave = async () => {
  isSaving.value = true;
  errorMessage.value = '';
  try {
    const updatedStory = await meService.assignGroupsToStory(props.story.id, selectedGroupIds.value);
    emit('groups-updated', updatedStory);
  } catch (error) {
    errorMessage.value = error.response?.data?.message || 'Failed to update group assignments.';
    console.error('Error assigning groups:', error);
  } finally {
    isSaving.value = false;
  }
};
</script>

<style scoped>
.modal-overlay { position: fixed; top: 0; left: 0; width: 100%; height: 100%; background-color: rgba(0, 0, 0, 0.6); display: flex; justify-content: center; align-items: center; z-index: 1000; }
.modal-content { background: var(--color-background); padding: var(--spacing-5); border-radius: var(--border-radius); box-shadow: var(--box-shadow); width: 90%; max-width: 500px; position: relative; }
.close-button { position: absolute; top: var(--spacing-3); right: var(--spacing-3); background: none; border: none; font-size: 1.5rem; cursor: pointer; }
.modal-actions { display: flex; justify-content: flex-end; gap: 1rem; margin-top: 1.5rem; }
.btn-cancel { background-color: transparent; color: var(--color-text); border: 1px solid var(--color-border); }
.btn-cancel:hover { background-color: var(--color-light); }
.status-message { color: #d9534f; margin-bottom: 1rem; }
.group-list {
  max-height: 300px;
  overflow-y: auto;
  border: 1px solid #ddd;
  padding: 1rem;
  border-radius: var(--border-radius);
  margin-top: 1rem;
}
.group-checkbox-item {
  display: flex;
  align-items: center;
  margin-bottom: 0.5rem;
}
.group-checkbox-item input {
  margin-right: 0.75rem;
}
.loading-state {
  padding: 2rem 0;
  text-align: center;
}
</style>