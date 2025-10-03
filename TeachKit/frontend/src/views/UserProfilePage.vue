<template>
  <div class="container">
    <h2>Hello {{user.username}}!</h2>

    <div v-if="user">
      <div class="profile-details">
        <p><strong>ID:</strong> {{ user.id }}</p>
        <p><strong>Username:</strong> {{ user.username }}</p>
        <p><strong>Email:</strong> {{ user.email }}</p>
        <p><strong>Admin:</strong> {{ user.role === 'administrator' ? 'Yes' : 'No' }}</p>
        <p><strong>Member Since:</strong> {{ formatDate(user.created_at) }}</p>
      </div>

      <div class="submissions-section">
        <div class="submissions-header">
          <h3>My Submissions</h3>
          <div class="submissions-actions">
            <RouterLink to="/" class="btn">New Submission</RouterLink>
          </div>
        </div>
        <div v-if="isLoadingSubmissions">
          <p>Loading submissions...</p>
        </div>
        <div v-else>
          <p v-if="message" class="status-message" :class="{ 'success': !message.includes('Failed') }">{{ message }}</p>
          <div v-if="submissions.length > 0">
            <table>
              <thead>
                <tr>
                  <th>Actions</th>
                  <th colspan="2">Text</th>
                  <th title="Flesch Reading Ease">FRE</th>
                  <th title="Flesch-Kincaid Grade">FK</th>
                  <th title="Gunning Fog Index">GFI</th>
                  <th title="Automated Readability Index">ARI</th>
                  <th title="SMOG Grade Level">SMOG</th>
                  <th title="Coleman-Liau Index">CLI</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="submission in submissions" :key="submission.id">
                  <td>
                    <div class="action-buttons">
                      <button @click="handleCopyText(submission.text_content)" class="icon-btn" title="Copy text to clipboard">
                        <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path></svg>
                      </button>
                      <button @click="handleGoToQuestions(submission.id)" class="icon-btn" title="Generate questions for this text">
                        <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"></path><line x1="12" y1="17" x2="12.01" y2="17"></line></svg>
                      </button>
                      <button @click="handleDeleteSubmission(submission.id)" class="icon-btn delete-icon-btn" title="Delete submission">
                        <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path><line x1="10" y1="11" x2="10" y2="17"></line><line x1="14" y1="11" x2="14" y2="17"></line></svg>
                      </button>
                    </div>
                  </td>
                  <td colspan="2" class="text-content-cell" :title="submission.text_content">
                    {{ truncateText(submission.text_content) }}
                  </td>
                  <td>{{ submission.flesch_reading_ease.toFixed(2) }}</td>
                  <td>{{ submission.flesch_kincaid_grade.toFixed(2) }}</td>
                  <td>{{ submission.gunning_fog_index.toFixed(2) }}</td>
                  <td>{{ submission.automated_readability_index.toFixed(2) }}</td>
                  <td>{{ submission.smog_grade_level.toFixed(2) }}</td>
                  <td>{{ submission.coleman_liau_index.toFixed(2) }}</td>
                </tr>
              </tbody>
            </table>
          </div>
          <p v-else-if="!message">You have no submissions yet.</p>
        </div>
      </div>
    </div>

    <div v-else>
      <p>Loading user profile...</p>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue';
import { storeToRefs } from 'pinia';
import meService from '@/services/me';
import { useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth';

const authStore = useAuthStore();
const { user } = storeToRefs(authStore);
const router = useRouter();

const submissions = ref([]);
const message = ref('');
const isLoadingSubmissions = ref(true);

const fetchSubmissions = async () => {
  isLoadingSubmissions.value = true;
  message.value = '';
  try {
    submissions.value = await meService.getMySubmissions();
  } catch (error) {
    if (error.response && error.response.status === 401) {
      // Unauthorized, likely token expired or invalid
      authStore.logout();
    } else {
      message.value = 'Failed to fetch submissions.';
      console.error('Error fetching submissions:', error);
    }
  } finally {
    isLoadingSubmissions.value = false;
  }
};

watch(
  user,
  (currentUser) => {
    if (currentUser) {
      fetchSubmissions();
    } else {
      submissions.value = [];
    }
  },
  { immediate: true }
);

const formatDate = (dateString) => {
  if (!dateString) return 'N/A';
  // Using toLocaleString for a user-friendly date format
  return new Date(dateString).toLocaleString();
};

const truncateText = (text, length = 80) => {
  if (!text || text.length <= length) {
    return text;
  }
  return text.substring(0, length) + '...';
};

const handleCopyText = async (text) => {
  try {
    await navigator.clipboard.writeText(text);
    message.value = 'Text copied to clipboard.';
    setTimeout(() => {
      if (message.value === 'Text copied to clipboard.') {
        message.value = '';
      }
    }, 3000);
  } catch (err) {
    message.value = 'Failed to copy text.';
    console.error('Failed to copy text: ', err);
  }
};

const handleGoToQuestions = (submissionId) => {
  router.push({ name: 'submission-questions', params: { id: submissionId } });
};

const handleDeleteSubmission = async (submissionId) => {
  if (!confirm('Are you sure you want to delete this submission? This action cannot be undone.')) {
    return;
  }

  try {
    await meService.deleteSubmission(submissionId);
    submissions.value = submissions.value.filter(
      (submission) => submission.id !== submissionId
    );
    message.value = 'Submission deleted successfully.';
    setTimeout(() => {
      if (message.value === 'Submission deleted successfully.') {
        message.value = '';
      }
    }, 3000);
  } catch (error) {
    if (error.response && error.response.status === 401) {
      authStore.logout();
    } else {
      message.value = 'Failed to delete submission.';
      console.error('Error deleting submission:', error);
    }
  }
};
</script>

<style scoped>
.profile-details p {
  margin: 0.5rem 0;
  font-size: 1.1rem;
}

.status-message {
  color: #d9534f;
  margin-top: 1rem;
}

.status-message.success {
  color: #5cb85c;
}

.submissions-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.submissions-header h3 {
  margin-bottom: 0;
}

.submissions-section {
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
  padding: 8px;
  text-align: left;
}

th {
  background-color: #f2f2f2;
}

.text-content-cell {
  max-width: 350px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  cursor: help;
}

.action-buttons {
  display: flex;
  align-items: center;
  gap: var(--spacing-2);
}

.icon-btn {
  background: none;
  border: none;
  cursor: pointer;
  padding: 5px;
  color: var(--color-text);
  transition: color 0.2s;
  display: flex;
  align-items: center;
}

.icon-btn:hover {
  color: var(--color-primary);
}

.delete-icon-btn {
  color: #d9534f;
}

.delete-icon-btn:hover {
  color: #c9302c;
}
</style>