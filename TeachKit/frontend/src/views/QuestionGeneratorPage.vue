<template>
  <div class="container">
    <div class="page-header">
      <h2>Question Generator</h2>
    </div>
    <div v-if="isLoadingSubmission">
      <p>Loading story...</p>
    </div>
    <div v-else-if="!submission">
      <p class="status-message">{{ message || 'Could not load story.' }}</p>
      <router-link to="/profile">Back to Profile</router-link>
    </div>
    <div v-else class="generator-content">
      <h3>Story Text</h3>
      <div class="text-display">
        <pre>{{ submission.text_content }}</pre>
      </div>

      <div v-if="remainingQuestions > 0">
        <div class="generation-options">
          <div class="form-group">
            <label for="question-type">Question Type:</label>
            <select id="question-type" v-model="selectedQuestionType">
              <option v-for="option in questionTypeOptions" :key="option.value" :value="option.value">
                {{ option.label }}
              </option>
            </select>
          </div>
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
        <p class="status-message">You have reached the maximum of {{ questionHardLimit }} questions.</p>
      </div>

      <p v-if="message && !isLoadingSubmission && !isGeneratingQuestions" class="status-message">{{ message }}</p>

      <div v-if="isGeneratingQuestions">
        <p>Generating...</p>
      </div>
      <GeneratedQuestions
        v-if="submission"
        :questions="questions"
        :submission-id="submission.id"
        @question-deleted="handleQuestionDeleted"
        @question-updated="handleQuestionUpdated"
        @update-message="handleUpdateMessage"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed, watch } from 'vue';
import { useRoute } from 'vue-router';
import meService from '@/services/me';
import { useAuthStore } from '@/stores/auth';
import GeneratedQuestions from '@/components/GeneratedQuestions.vue';

const route = useRoute();
const authStore = useAuthStore();

const submission = ref(null);
const questions = ref([]);
const isLoadingSubmission = ref(true);
const isGeneratingQuestions = ref(false);
const message = ref('');
const numQuestions = ref(5);
const keywords = ref('');
const selectedGradeLevel = ref(null);
const selectedQuestionType = ref('short_answer');

const gradeLevelOptions = [
  { label: 'Any', value: null },
  { label: 'Starter - 1st Grade', value: 'starter-1' },
  { label: '2nd - 3rd Grade', value: '2-3' },
  { label: '4th - 6th Grade', value: '4-6' },
  { label: '7th - 8th Grade', value: '7-8' },
  { label: '9th - 10th Grade', value: '9-10' },
  { label: '11th - 12th Grade', value: '11-12' },
];

const questionTypeOptions = [
  { label: 'Short Answer', value: 'short_answer' },
  { label: 'Multiple Choice', value: 'multiple_choice' },
];

const questionHardLimit = computed(() => authStore.user?.question_hard_limit ?? 10);
const remainingQuestions = computed(() => questionHardLimit.value - questions.value.length);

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
    submission.value = await meService.getStory(submissionId);

    // Then, try to fetch existing questions
    try {
      const questionsData = await meService.getStoryQuestions(submissionId);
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
      message.value = 'Story not found.';
    } else {
      message.value = 'Failed to load the story data.';
      console.error('Error fetching story:', error);
    }
  } finally {
    isLoadingSubmission.value = false;
  }
});

const handleGenerateQuestions = async () => {
  if (!submission.value || isGeneratingQuestions.value || remainingQuestions.value <= 0) return;

  if (questions.value.length === questionHardLimit.value) {
    message.value = 'You have already reached the maximum number of questions allowed for your account.';
    return;
  }

  isGeneratingQuestions.value = true;
  message.value = 'Generating questions...';

  try {
    const generationOptions = {
      limit: numQuestions.value,
      focus_words: keywords.value ? keywords.value.split(',').map((k) => k.trim()).filter((k) => k) : [],
      question_type: selectedQuestionType.value,
    };
    if (selectedGradeLevel.value) {
      generationOptions.grade_level = selectedGradeLevel.value;
    }
    const response = await meService.generateStoryQuestions(submission.value.id, generationOptions);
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

const handleQuestionDeleted = (questionId) => {
  questions.value = questions.value.filter((q) => q.id !== questionId);
};

const handleQuestionUpdated = (updatedQuestion) => {
  const index = questions.value.findIndex((q) => q.id === updatedQuestion.id);
  if (index !== -1) {
    questions.value[index] = updatedQuestion;
  }
};

const handleUpdateMessage = (newMessage) => {
  message.value = newMessage;
  // Clear the message after 3 seconds
  setTimeout(() => {
    if (message.value === newMessage) message.value = '';
  }, 3000);
};
</script>


<style scoped>
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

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
  height: 40px; /* Consistent height for inputs */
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

</style>