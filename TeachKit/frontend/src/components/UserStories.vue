<template>
  <div class="stories-section">
    <div class="stories-header">
      <h3>My Stories</h3>
      <div class="stories-actions">
        <RouterLink to="/" class="btn">New Story</RouterLink>
      </div>
    </div>
    <div v-if="isLoading">
      <p>Loading stories...</p>
    </div>
    <div v-else>
      <p v-if="message" class="status-message" :class="{ 'success': !message.includes('Failed') }">{{ message }}</p>
      <div v-if="stories.length > 0">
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
            <tr v-for="story in stories" :key="story.id">
              <td>
                <div class="action-buttons">
                  <button @click="$emit('copy-text', story.text_content)" class="icon-btn" title="Copy text to clipboard">
                    <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path></svg>
                  </button>
                  <button @click="$emit('edit-story', story)" class="icon-btn" title="Edit story text">
                    <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 3a2.828 2.828 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5L17 3z"></path></svg>
                  </button>
                  <button @click="$emit('go-to-questions', story.id)" class="icon-btn" title="Generate questions for this text">
                    <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"></path><line x1="12" y1="17" x2="12.01" y2="17"></line></svg>
                  </button>
                  <button @click="$emit('delete-story', story.id)" class="icon-btn delete-icon-btn" title="Delete story">
                    <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path><line x1="10" y1="11" x2="10" y2="17"></line><line x1="14" y1="11" x2="14" y2="17"></line></svg>
                  </button>
                </div>
              </td>
              <td colspan="2" class="text-content-cell" :title="story.text_content">
                {{ truncateText(story.text_content) }}
              </td>
              <td>{{ story.flesch_reading_ease.toFixed(2) }}</td>
              <td>{{ story.flesch_kincaid_grade.toFixed(2) }}</td>
              <td>{{ story.gunning_fog_index.toFixed(2) }}</td>
              <td>{{ story.automated_readability_index.toFixed(2) }}</td>
              <td>{{ story.smog_grade_level.toFixed(2) }}</td>
              <td>{{ story.coleman_liau_index.toFixed(2) }}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <p v-else-if="!message">You have no stories yet.</p>
    </div>
  </div>
</template>

<script setup>
import { RouterLink } from 'vue-router';

defineProps({
  stories: {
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

defineEmits(['copy-text', 'edit-story', 'go-to-questions', 'delete-story']);

const truncateText = (text, length = 80) => {
  if (!text || text.length <= length) {
    return text;
  }
  return text.substring(0, length) + '...';
};
</script>

<style scoped>
.status-message {
  color: #d9534f;
  margin-top: 1rem;
}

.status-message.success {
  color: #5cb85c;
}

.stories-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.stories-header h3 {
  margin-bottom: 0;
}

.stories-section {
  margin-top: 2rem;
}

/* Styles from UserProfilePage.vue that are specific to the stories table */
table { width: 100%; border-collapse: collapse; margin-top: 1rem; }
th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
th { background-color: #f2f2f2; }
.text-content-cell { max-width: 350px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; cursor: help; }
.action-buttons { display: flex; align-items: center; gap: var(--spacing-2); }
.icon-btn { background: none; border: none; cursor: pointer; padding: 5px; color: var(--color-text); transition: color 0.2s; display: flex; align-items: center; }
.icon-btn:hover { color: var(--color-primary); }
.delete-icon-btn { color: #d9534f; }
.delete-icon-btn:hover { color: #c9302c; }
</style>