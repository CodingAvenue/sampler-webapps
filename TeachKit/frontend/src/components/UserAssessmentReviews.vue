<template>
  <div class="stories-section">
    <div class="stories-header">
      <h3>Story Assessments For Reviews</h3>
    </div>
    <div v-if="isLoading">
      <p>Loading assessment reviews...</p>
    </div>
    <div v-else>
      <div v-if="reviews.length > 0">
        <table>
          <thead>
            <tr>
              <th>Pending</th>
              <th>Story Text</th>
              <th>Answered By</th>
              <th>Submitted On</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="review in reviews" :key="review.id">
              <td class="pending-cell">
                <span v-if="review.is_pending === true">Yes</span>
                <span v-else>No</span>
              </td>
              <td class="text-content-cell" :title="review.story_text">
                {{ truncateText(review.story_text) }}
              </td>
              <td>{{ review.explorer_username }}</td>
              <td>{{ formatDate(review.completed_at) }}</td>
              <td>
                <div class="action-buttons">
                  <button 
                    v-if="review.is_pending"
                    @click="$emit('review-assessment', { reviewId: review.review_id, storyText: review.story_text })" 
                    class="btn btn-secondary"
                  >
                    Review
                  </button>
                  <button v-else class="btn btn-completed" disabled>
                    Review Completed
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <p v-else>There are no assessments pending review.</p>
    </div>
  </div>
</template>

<script setup>
defineProps({
  reviews: {
    type: Array,
    required: true,
  },
  isLoading: {
    type: Boolean,
    default: false,
  },
});

defineEmits(['review-assessment']);

const truncateText = (text, length = 50) => {
  if (!text || text.length <= length) {
    return text;
  }
  return text.substring(0, length) + '...';
};

const formatDate = (dateString) => {
  if (!dateString) return 'N/A';
  return new Date(dateString).toLocaleString();
};
</script>

<style scoped>
.stories-section { margin-top: 2rem; }
.stories-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem; }
.stories-header h3 { margin-bottom: 0; }

table { width: 100%; border-collapse: collapse; margin-top: 1rem; }
th, td { border: 1px solid #ddd; padding: 8px; text-align: left; vertical-align: middle; }
th { background-color: #f2f2f2; }
.text-content-cell { max-width: 350px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; cursor: help; }
.pending-cell { text-align: center; width: 100px; }
.action-buttons { display: flex; align-items: center; gap: var(--spacing-2); }
.btn { font-size: 0.9rem; padding: 5px 10px; }
.btn-completed {
  background-color: #5cb85c;
  color: white;
  cursor: not-allowed;
  opacity: 0.8;
}
</style>