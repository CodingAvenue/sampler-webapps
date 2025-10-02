<script setup>
import { ref, onMounted, computed, watch } from 'vue';
import { useRoute } from 'vue-router';
import meService from '@/services/me';
import { useAuthStore } from '@/stores/auth';

const route = useRoute();
const authStore = useAuthStore();

const submission = ref(null);
const questions = ref([]);
const isLoadingSubmission = ref(true);
const isGeneratingQuestions = ref(false);
const message = ref('');
const numQuestions = ref(5);
const keywords = ref('');
const lockedQuestionIds = ref(new Set());
const selectedGradeLevel = ref(null);

const gradeLevelOptions = [
  { label: 'Any', value: null },
  { label: 'Starter - 1st Grade', value: 'starter-1' },
  { label: '2nd - 3rd Grade', value: '2-3' },
  { label: '4th - 6th Grade', value: '4-6' },
  { label: '7th - 8th Grade', value: '7-8' },
  { label: '9th - 10th Grade', value: '9-10' },
  { label: '11th - 12th Grade', value: '11-12' },
];

const questionsLimit = 10;
const remainingQuestions = computed(() => questionsLimit - questions.value.length);

watch(remainingQuestions, (newMax) => {
  // If we can still generate questions, clamp the value.
  if (newMax > 0) {
    if (numQuestions.value > newMax) {
      numQuestions.value = newMax;
    }
  }
});

onMounted(async () => {
  const submissionId = route.params.id;
  if (!submissionId) {
    message.value = 'No submission ID provided.';
    isLoadingSubmission.value = false;
    return;
  }

  try {
    // Fetch submission text first, as it's essential
    submission.value = await meService.getSubmission(submissionId);

    // Then, try to fetch existing questions
    try {
      const questionsData = await meService.getSubmissionQuestions(submissionId);
      if (questionsData && Array.isArray(questionsData)) {
        questions.value = questionsData;
      }
    } catch (questionError) {
      // Ignore 404 for questions, as it just means none exist yet.
      // Log other errors.
      if (questionError.response?.status !== 404) {
        console.error('Could not fetch existing questions:', questionError);
      }
    }
  } catch (error) {
    if (error.response && error.response.status === 401) {
      authStore.logout();
    } else if (error.response && error.response.status === 404) {
      message.value = 'Submission not found.';
    } else {
      message.value = 'Failed to load the submission data.';
      console.error('Error fetching submission:', error);
    }
  } finally {
    isLoadingSubmission.value = false;
  }
});

const handleGenerateQuestions = async () => {
  if (!submission.value || isGeneratingQuestions.value || remainingQuestions.value <= 0) return;

  isGeneratingQuestions.value = true;
  message.value = 'Generating questions...';

  const lockedQuestions = questions.value.filter((q) => lockedQuestionIds.value.has(q.id));

  try {
    const generationOptions = {
      limit: numQuestions.value,
      focus_words: keywords.value ? keywords.value.split(',').map((k) => k.trim()).filter((k) => k) : [],
      locked_question_ids: Array.from(lockedQuestionIds.value),
    };
    if (selectedGradeLevel.value) {
      generationOptions.grade_level = selectedGradeLevel.value;
    }
    const response = await meService.generateSubmissionQuestions(submission.value.id, generationOptions);
    // Replace unlocked questions with the new set, keeping the locked ones.
    //questions.value = [...lockedQuestions, ...response];
    questions.value = response;
    message.value = 'Questions generated successfully!';
  } catch (error) {
    if (error.response && error.response.status === 401) {
      authStore.logout();
    } else {
      message.value = 'Failed to generate questions. Please try again.';
      console.error('Error generating questions:', error);
    }
  } finally {
    isGeneratingQuestions.value = false;
  }
};

const handleLockQuestion = (questionId) => {
  if (lockedQuestionIds.value.has(questionId)) {
    lockedQuestionIds.value.delete(questionId);
  } else {
    lockedQuestionIds.value.add(questionId);
  }
};

const handleDeleteQuestion = async (questionId) => {
  if (confirm('Are you sure you want to delete this question?')) {
    try {
      await meService.deleteSubmissionQuestion(submission.value.id, questionId);

      questions.value = questions.value.filter((q) => q.id !== questionId);
      // Also remove from the locked set if it was locked
      if (lockedQuestionIds.value.has(questionId)) {
        lockedQuestionIds.value.delete(questionId);
      }
      message.value = 'Question deleted successfully.';
      setTimeout(() => {
        if (message.value === 'Question deleted successfully.') message.value = '';
      }, 3000);
    } catch (error) {
      if (error.response && error.response.status === 401) {
        authStore.logout();
      } else {
        message.value = 'Failed to delete question.';
        console.error('Error deleting question:', error);
      }
    }
  }
};
</script>

<template>
  <div class="container">
    <h2>Question Generator</h2>

    <div v-if="isLoadingSubmission">
      <p>Loading submission...</p>
    </div>
    <div v-else-if="!submission">
      <p class="status-message">{{ message || 'Could not load submission.' }}</p>
      <router-link to="/profile">Back to Profile</router-link>
    </div>
    <div v-else class="generator-content">
      <h3>Submission Text</h3>
      <div class="text-display">
        <pre>{{ submission.text_content }}</pre>
      </div>

      <div v-if="remainingQuestions > 0">
        <div class="generation-options">
          <div class="form-group">
            <label for="num-questions">Number of Questions to Generate:</label>
            <input type="number" id="num-questions" v-model.number="numQuestions" min="1" :max="remainingQuestions" />
          </div>
          <div class="form-group">
            <label for="grade-level">Grade Level Target:</label>
            <select id="grade-level" v-model="selectedGradeLevel">
              <option v-for="option in gradeLevelOptions" :key="option.value" :value="option.value">
                {{ option.label }}
              </option>
            </select>
          </div>
          <div class="form-group">
            <label for="keywords">Keywords (comma-separated):</label>
            <input type="text" id="keywords" v-model="keywords" placeholder="e.g., readability, Flesch" />
          </div>
        </div>

        <button @click="handleGenerateQuestions" :disabled="isGeneratingQuestions" class="generate-btn">
          {{ isGeneratingQuestions ? 'Generating...' : 'Generate Questions' }}
        </button>
      </div>
      <div v-else>
        <p class="status-message">You have reached the maximum of 10 questions.</p>
      </div>

      <p v-if="message && !isLoadingSubmission && !isGeneratingQuestions" class="status-message">{{ message }}</p>

      <div v-if="isGeneratingQuestions">
        <p>Generating...</p>
      </div>
      <div v-if="questions.length > 0" class="results-container">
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
                  <button @click="handleLockQuestion(question.id)" class="icon-btn" :class="{ locked: lockedQuestionIds.has(question.id) }" title="Lock question">
                    <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"></rect><path d="M7 11V7a5 5 0 0 1 10 0v4"></path></svg>
                  </button>
                  <button @click="handleDeleteQuestion(question.id)" class="icon-btn delete-icon-btn" title="Delete question">
                    <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path><line x1="10" y1="11" x2="10" y2="17"></line><line x1="14" y1="11" x2="14" y2="17"></line></svg>
                  </button>
                </div>
              </td>
              <td>{{ question.question_text }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<style scoped>
.generator-content {
  margin-top: 1rem;
}

.text-display {
  background-color: #f8f9fa;
  border: 1px solid #dee2e6;
  border-radius: var(--border-radius);
  padding: 1rem;
  margin-top: 1rem;
  max-height: 400px;
  overflow-y: auto;
}

.text-display pre {
  margin: 0;
  font-family: inherit;
  font-size: 1rem;
  white-space: pre-wrap; /* Ensures text wraps */
  word-wrap: break-word;
}

.generation-options {
  display: flex;
  gap: 2rem;
  margin-top: 1.5rem;
}

.form-group {
  display: flex;
  flex-direction: column;
  flex: 1; /* Allow form groups to grow and fill space equally */
  justify-content: space-between; /* Aligns labels to top and inputs to bottom */
}

.form-group label {
  margin-bottom: 0.5rem;
}

.form-group input,
.form-group select {
  padding: 8px;
  border: 1px solid #ccc;
  border-radius: var(--border-radius);
  font-size: 1rem;
  width: 100%; /* Ensure input takes full width of the form-group */
  box-sizing: border-box; /* Include padding and border in the element's total width */
}

.generate-btn {
  font-size: 1.2rem;
  padding: 10px 20px;
  margin-top: 1.5rem;
}

.generate-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.status-message {
  margin-top: 1rem;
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

.delete-icon-btn {
  color: #d9534f;
}

.delete-icon-btn:hover {
  color: #c9302c;
}
</style>