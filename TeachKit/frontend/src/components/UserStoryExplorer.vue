<template>
  <div class="stories-section">
    <div class="stories-header">
      <h3>Explore Stories</h3>
    </div>
    <div v-if="isLoading">
      <p>Loading stories for exploration...</p>
    </div>
    <div v-else>
      <p v-if="message" class="status-message">{{ message }}</p>
      <div v-if="stories.length > 0">
        <table>
          <thead>
            <tr>
              <th>Actions</th>
              <th colspan="2">Text</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="story in stories" :key="story.id">
              <td>
                <div class="action-buttons">
                  <button @click="handleStartExploration(story.id)" class="btn" title="Explore this story">
                    Explore
                  </button>
                </div>
              </td>
              <td colspan="2" class="text-content-cell" :title="story.text_content">
                {{ truncateText(story.text_content) }}
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <p v-else-if="!message">No stories available for exploration yet.</p>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import storiesService from '@/services/stories';

const router = useRouter();
const stories = ref([]);
const isLoading = ref(true);
const message = ref('');

onMounted(async () => {
  try {
    stories.value = await storiesService.getPublicStories();
  } catch (error) {
    console.error('Failed to fetch stories for exploration:', error);
    message.value = 'Could not load stories for exploration.';
  } finally {
    isLoading.value = false;
  }
});

const handleStartExploration = (storyId) => {
  router.push({ name: 'story-exploration', params: { id: storyId } });
};

const truncateText = (text, length = 80) => {
  if (!text || text.length <= length) {
    return text;
  }
  return text.substring(0, length) + '...';
};
</script>

<style scoped>
.stories-section { margin-top: 2rem; }
.stories-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem; }
.stories-header h3 { margin-bottom: 0; }
.status-message { color: #d9534f; margin-top: 1rem; }

table { width: 100%; border-collapse: collapse; margin-top: 1rem; }
th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
th { background-color: #f2f2f2; }
.text-content-cell { max-width: 350px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; cursor: help; }
.action-buttons { display: flex; align-items: center; gap: var(--spacing-2); }
.btn { font-size: 0.9rem; padding: 5px 10px; }
</style>