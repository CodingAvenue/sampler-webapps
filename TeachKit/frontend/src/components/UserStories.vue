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
              <th>Assigned Groups</th>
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
                <div class="public-toggle-container" title="Toggle public visibility">
                  <label class="switch">
                    <input type="checkbox" :checked="story.is_public" @change="$emit('toggle-public', story)">
                    <span class="slider round"></span>
                  </label>
                </div>
                <div class="action-buttons">
                  <button @click="$emit('edit-story', story)" class="icon-btn" title="Edit story text">
                    <EditIcon />
                  </button>
                  <button @click="$emit('assign-groups', story)" class="icon-btn" title="Assign to groups">
                    <GroupsIcon />
                  </button>
                  <button @click="$emit('go-to-questions', story.id)" class="icon-btn" title="Generate questions for this text">
                    <QuestionIcon />
                  </button>
                  <button @click="$emit('delete-story', story.id)" class="icon-btn delete-icon-btn" title="Delete story">
                    <DeleteIcon />
                  </button>
                </div>
              </td>
              <td class="groups-cell">
                <div class="group-tags">
                  <span v-if="story.is_public" class="group-tag public-tag" title="This story is public and accessible by explorers.">
                    Public
                  </span>
                  <span v-for="group in story.groups" :key="group.id" class="group-tag" :title="group.name">
                    {{ group.name }}
                  </span>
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

import EditIcon from '@/components/icons/EditIcon.vue';
import GroupsIcon from '@/components/icons/GroupsIcon.vue';
import QuestionIcon from '@/components/icons/QuestionIcon.vue';
import DeleteIcon from '@/components/icons/DeleteIcon.vue';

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

defineEmits(['edit-story', 'assign-groups', 'go-to-questions', 'delete-story', 'toggle-public']);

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
td:first-child {
  display: flex;
  align-items: center;
}
.text-content-cell { max-width: 300px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; cursor: help; }
.action-buttons { display: flex; align-items: center; gap: var(--spacing-2); }
.icon-btn { background: none; border: none; cursor: pointer; padding: 5px; color: var(--color-text); transition: color 0.2s; display: flex; align-items: center; }
.icon-btn:hover { color: var(--color-primary); }
.delete-icon-btn { color: #d9534f; }
.delete-icon-btn:hover { color: #c9302c; }
.groups-cell { max-width: 200px; }
.group-tags { display: flex; flex-wrap: wrap; gap: 4px; }
.group-tag {
  background-color: #e9ecef;
  color: #495057;
  padding: 2px 6px;
  border-radius: var(--border-radius);
  font-size: 0.8rem;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 150px;
  display: inline-block;
}
.public-tag {
  background-color: #5cb85c;
  color: white;
  font-weight: 500;
}

.public-toggle-container {
  margin-right: 1rem;
}

/* The switch - the box around the slider */
.switch {
  position: relative;
  display: inline-block;
  width: 44px;
  height: 24px;
}

/* Hide default HTML checkbox */
.switch input {
  opacity: 0;
  width: 0;
  height: 0;
}

/* The slider */
.slider {
  position: absolute;
  cursor: pointer;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: #ccc;
  -webkit-transition: .4s;
  transition: .4s;
}

.slider:before {
  position: absolute;
  content: "";
  height: 16px;
  width: 16px;
  left: 4px;
  bottom: 4px;
  background-color: white;
  -webkit-transition: .4s;
  transition: .4s;
}

input:checked + .slider { background-color: var(--color-primary, #2196F3); }
input:checked + .slider:before { -webkit-transform: translateX(20px); -ms-transform: translateX(20px); transform: translateX(20px); }
.slider.round { border-radius: 34px; }
.slider.round:before { border-radius: 50%; }
</style>