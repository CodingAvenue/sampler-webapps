<template>
  <div class="modal-overlay" @click.self="$emit('close')">
    <div class="modal-content">
      <button class="close-button" @click="$emit('close')">&times;</button>
      <h3>Edit Story</h3>

      <form @submit.prevent="handleSave">
        <div class="form-group">
          <label for="story_text">Story Text</label>
          <textarea id="story_text" v-model="editableStory.text_content" rows="10" required></textarea>
          <p class="warning-message">
            Warning: Updating the story text will rescore the readability of the story and will remove all existing questions of the story as well as all related assessments and assessment answers.
          </p>
        </div>

        <p v-if="errorMessage" class="status-message">{{ errorMessage }}</p>

        <div class="modal-actions">
          <button type="button" class="btn-cancel" @click="$emit('close')">Cancel</button>
          <button type="submit" class="btn" :disabled="isSaving">
            {{ isSaving ? 'Saving...' : 'Save Changes' }}
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue';
import meService from '@/services/me';

const props = defineProps({
  story: {
    type: Object,
    required: true,
  },
});

const emit = defineEmits(['close', 'story-updated']);

const editableStory = ref({});
const isSaving = ref(false);
const errorMessage = ref('');

watch(
  () => props.story,
  (newStory) => {
    editableStory.value = { ...newStory };
  },
  { immediate: true, deep: true }
);

const handleSave = async () => {
  isSaving.value = true;
  errorMessage.value = '';
  try {
    const payload = {
      text: editableStory.value.text_content,
    };
    // Assuming a meService.updateSubmission method exists.
    const updatedStory = await meService.updateSubmission(
      editableStory.value.id,
      payload
    );
    emit('story-updated', updatedStory);
  } catch (error) {
    errorMessage.value = error.response?.data?.message || 'Failed to update story. Please try again.';
    console.error('Error updating story:', error);
  } finally {
    isSaving.value = false;
  }
};
</script>

<style scoped>
/* Reusing styles from other modals for consistency */
.modal-overlay {
  position: fixed; top: 0; left: 0; width: 100%; height: 100%;
  background-color: rgba(0, 0, 0, 0.6);
  display: flex; justify-content: center; align-items: center; z-index: 1000;
}
.modal-content {
  background: var(--color-background); padding: var(--spacing-5);
  border-radius: var(--border-radius); box-shadow: var(--box-shadow);
  width: 90%; max-width: 600px; position: relative;
}
.close-button {
  position: absolute; top: var(--spacing-3); right: var(--spacing-3);
  background: none; border: none; font-size: 1.5rem; cursor: pointer;
}
.modal-actions { display: flex; justify-content: flex-end; gap: 1rem; margin-top: 1.5rem; }
.btn-cancel { background-color: transparent; color: var(--color-text); border: 1px solid var(--color-border); }
.btn-cancel:hover { background-color: var(--color-light); }
textarea { width: 100%; padding: var(--spacing-2) var(--spacing-3); border: 1px solid var(--color-border); border-radius: var(--border-radius); box-sizing: border-box; resize: vertical; }
.status-message { color: #d9534f; margin-top: 1rem; }
.form-group { margin-bottom: 1rem; }
.form-group label { display: block; margin-bottom: 0.5rem; }
.warning-message {
  color: #d9534f; /* Red color for warning */
  font-size: 0.9rem;
  margin-top: 0.75rem;
}
</style>