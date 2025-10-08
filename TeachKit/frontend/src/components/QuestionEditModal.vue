<template>
  <div class="modal-overlay" @click.self="$emit('close')">
    <div class="modal-content">
      <button class="close-button" @click="$emit('close')">&times;</button>
      <h3>Edit Question</h3>

      <form @submit.prevent="handleSave">
        <div class="form-group">
          <label for="question_text">Question Text</label>
          <textarea id="question_text" v-model="editableQuestion.question_text" rows="4" required></textarea>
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
  question: {
    type: Object,
    required: true,
  },
  submissionId: {
    type: [Number, String],
    required: true,
  },
});

const emit = defineEmits(['close', 'question-updated']);

const editableQuestion = ref({});
const isSaving = ref(false);
const errorMessage = ref('');

watch(
  () => props.question,
  (newQuestion) => {
    editableQuestion.value = { ...newQuestion };
  },
  { immediate: true, deep: true }
);

const handleSave = async () => {
  isSaving.value = true;
  errorMessage.value = '';
  try {
    const payload = {
      question_text: editableQuestion.value.question_text,
    };
    const updatedQuestion = await meService.updateSubmissionQuestion(
      props.submissionId,
      editableQuestion.value.id,
      payload
    );
    emit('question-updated', updatedQuestion);
  } catch (error) {
    errorMessage.value = error.response?.data?.message || 'Failed to update question. Please try again.';
    console.error('Error updating question:', error);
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
  width: 90%; max-width: 500px; position: relative;
}
.close-button {
  position: absolute; top: var(--spacing-3); right: var(--spacing-3);
  background: none; border: none; font-size: 1.5rem; cursor: pointer;
}
.modal-actions {
  display: flex; justify-content: flex-end; gap: 1rem; margin-top: 1.5rem;
}
.btn-cancel {
  background-color: transparent; color: var(--color-text);
  border: 1px solid var(--color-border);
}
.btn-cancel:hover { background-color: var(--color-light); }
textarea, .form-group input {
  width: 100%; padding: var(--spacing-2) var(--spacing-3);
  border: 1px solid var(--color-border); border-radius: var(--border-radius);
  box-sizing: border-box; resize: vertical;
}
.status-message { color: #d9534f; margin-top: 1rem; }
.form-group { margin-bottom: 1rem; }
.form-group label { display: block; margin-bottom: 0.5rem; }
</style>