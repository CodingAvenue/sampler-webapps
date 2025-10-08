<template>
  <div v-if="questions.length > 0" class="results-container">
    <p v-if="message" class="status-message">{{ message }}</p>
    <p v-if="editMessage" class="status-message">{{ editMessage }}</p>

    <h3>Generated Questions:</h3>
    <table>
      <thead>
        <tr>
          <th>Actions</th>
          <th>Question</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="question in questions" :key="question.id">
          <td>
            <div class="action-buttons">
              <button @click="handleLockQuestion(question)" class="icon-btn" :class="{ locked: question.edel_lock }" title="Lock question">
                <svg v-if="question.edel_lock" xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"></rect><path d="M7 11V7a5 5 0 0 1 10 0v4"></path></svg>
                <svg v-else xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <rect x="3" y="11" width="18" height="11" rx="2" ry="2"></rect>
                  <path d="M7 11V7a5 5 0 0 1 9.9-1"></path>
                </svg>
              </button>
              <button @click="handleEditQuestion(question)" class="icon-btn" title="Edit question" :disabled="question.edel_lock">
                <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 3a2.828 2.828 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5L17 3z"></path></svg>
              </button>
              <button @click="handleDeleteQuestion(question)" class="icon-btn delete-icon-btn" title="Delete question" :disabled="question.edel_lock">
                <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path><line x1="10" y1="11" x2="10" y2="17"></line><line x1="14" y1="11" x2="14" y2="17"></line></svg>
              </button>
            </div>
          </td>
          <td class="question-text-cell">
            <button
              v-if="question.choices && question.choices.length"
              @click="handleShowChoices(question)"
              class="icon-btn choices-btn"
              title="View Choices"
            >
              !
            </button>
            <span>{{ question.question_text }}</span></td>
        </tr>
      </tbody>
    </table>
  </div>

  <QuestionChoicesModal
    v-if="showChoicesModal && selectedQuestionForChoices"
    :question_text="selectedQuestionForChoices.question_text"
    :choices="selectedQuestionForChoices.choices"
    :correct_answer_index="selectedQuestionForChoices.correct_answer_index"
    @close="handleCloseChoicesModal" />

  <QuestionEditModal
    v-if="showEditModal && selectedQuestionForEdit"
    :question="selectedQuestionForEdit"
    :submission-id="submissionId"
    @close="handleCloseEditModal"
    @question-updated="handleQuestionUpdated"
  />
</template>

<script setup>
import { ref } from 'vue';
import meService from '@/services/me';
import QuestionChoicesModal from '@/components/QuestionChoicesModal.vue';
import QuestionEditModal from '@/components/QuestionEditModal.vue';

const props = defineProps({
  questions: {
    type: Array,
    required: true
  },
  submissionId: {
    type: [Number, String],
    required: true,
  }
});

const emit = defineEmits(['question-deleted', 'update-message', 'question-updated']);

const showChoicesModal = ref(false);
const selectedQuestionForChoices = ref(null);
const showEditModal = ref(false);
const selectedQuestionForEdit = ref(null);
const editMessage = ref('');

const message = ref('');

const handleLockQuestion = async (question) => {
  // Optimistically update UI
  const originalLockState = question.edel_lock;
  question.edel_lock = !question.edel_lock;

  try {
    const updatedQuestion = await meService.lockSubmissionQuestion(props.submissionId, question.id);
    // API call successful, UI is already updated.
    // Optionally, update the question object with the response to ensure consistency.
    Object.assign(question, updatedQuestion);
    message.value = `Question ${question.edel_lock ? 'locked' : 'unlocked'}.`;
    setTimeout(() => { message.value = '' }, 3000);
  } catch (error) {
    // Revert UI on failure
    question.edel_lock = originalLockState;
    emit('update-message', 'Failed to update lock status. Please try again.');
    console.error('Error locking question:', error);
  }
};

const handleDeleteQuestion = async (question) => {
  if (question.edel_lock) return;

  if (confirm('Are you sure you want to delete this question?')) {
    try {
      await meService.deleteSubmissionQuestion(props.submissionId, question.id);
      emit('question-deleted', question.id);
      emit('update-message', 'Question deleted successfully.');
    } catch (error) {
      emit('update-message', 'Failed to delete question.');
      console.error('Error deleting question:', error);
    }
  }
};

const handleShowChoices = (question) => {
  selectedQuestionForChoices.value = question;
  showChoicesModal.value = true;
};

const handleCloseChoicesModal = () => {
  showChoicesModal.value = false;
  selectedQuestionForChoices.value = null;
};

const handleEditQuestion = (question) => {
  if (question.edel_lock) return;
  selectedQuestionForEdit.value = question;
  showEditModal.value = true;
};

const handleCloseEditModal = () => {
  showEditModal.value = false;
  selectedQuestionForEdit.value = null;
};

const handleQuestionUpdated = (updatedQuestion) => {
  emit('question-updated', updatedQuestion);
  handleCloseEditModal();
  editMessage.value = 'Question updated successfully.';
  setTimeout(() => { editMessage.value = '' }, 3000);
};

</script>

<style scoped>
.status-message {
  margin-bottom: 1rem;
  font-weight: 500;
}

.results-container {
  margin-top: 2rem;
}

table {
  width: 100%;
  border-collapse: collapse;
  margin-top: 1rem;
}

th,
td {
  border: 1px solid #ddd;
  padding: 12px;
  text-align: left;
  vertical-align: middle;
}

th {
  background-color: #f2f2f2;
}

th:first-child,
td:first-child {
  width: 120px;
  text-align: center;
}

.action-buttons {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 1rem;
}

.question-text-cell {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}
.icon-btn {
  background: none;
  border: none;
  cursor: pointer;
  padding: 5px;
  color: var(--color-text, #333);
  transition: color 0.2s;
  display: flex;
  align-items: center;
}

.icon-btn:hover {
  color: var(--color-primary, #007bff);
}

.icon-btn.locked {
  color: var(--color-primary, #007bff);
}

.icon-btn:disabled {
  color: #ccc;
  cursor: not-allowed;
}

.delete-icon-btn {
  color: #d9534f;
}

.delete-icon-btn:hover {
  color: #c9302c;
}

.choices-btn {
  font-weight: bold;
  border: 1px solid var(--color-primary);
  border-radius: 50%;
  width: 24px;
  height: 24px;
  display: inline-flex;
  justify-content: center;
  align-items: center;
  padding: 0;
}
</style>