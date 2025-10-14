<template>
  <div class="container">
    <!-- User Profile Details -->
    <h2 v-if="user">Hello {{user.username}}!</h2>

    <div v-if="user">
      <div class="profile-details">
        <p><strong>ID:</strong> {{ user.id }}</p>
        <p><strong>Username:</strong> {{ user.username }}</p>
        <p><strong>Email:</strong> {{ user.email }}</p>
        <p><strong>Admin:</strong> {{ user.role === 'administrator' ? 'Yes' : 'No' }}</p>
        <p><strong>Member Since:</strong> {{ formatDate(user.created_at) }}</p>
      </div>

      <!-- Conditionally render based on user role -->
      <UserStories v-if="user.role !== 'explorer'"
        :stories="stories"
        :is-loading="isLoadingStories"
        :message="message"
        @copy-text="handleCopyText"
        @edit-story="handleEditStory"
        @go-to-questions="handleGoToQuestions"
        @delete-story="handleDeleteStory"
      />
      <UserAssessmentReviews v-if="user.role !== 'explorer'"
        :reviews="assessmentReviews"
        :is-loading="isLoadingReviews"
        @review-assessment="handleReviewAssessment"
      />


      <UserStoryExplorer v-else
        :is-loading="isLoadingStories"
        :message="message"
        @go-to-questions="handleGoToQuestions"
      />
    </div>

    <div v-else>
      <p>Loading user profile...</p>
    </div>

    <StoryEditModal
      v-if="showStoryEditModal && editingStory"
      :story="editingStory"
      @close="handleCloseStoryEditModal"
      @story-updated="handleStoryUpdated"
    />
  </div>
</template>

<script setup>
import { ref, watch, computed } from 'vue';
import { storeToRefs } from 'pinia';
import meService from '@/services/me';
import assessmentReviewsService from '@/services/assessmentReviews';
import { useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import UserStories from '@/components/UserStories.vue';
import UserStoryExplorer from '@/components/UserStoryExplorer.vue';
import UserAssessmentReviews from '@/components/UserAssessmentReviews.vue';
import StoryEditModal from '@/components/StoryEditModal.vue';
import AssessmentReviewPage from './AssessmentReviewPage.vue';

const authStore = useAuthStore();
const { user } = storeToRefs(authStore);
const router = useRouter();

const stories = ref([]);
const message = ref('');
const assessmentReviews = ref([]);
const isLoadingStories = ref(true);
const isLoadingReviews = ref(true);
const showStoryEditModal = ref(false);
const editingStory = ref(null);

const isExplorer = computed(() => user.value?.role === 'explorer');

const fetchStories = async () => {
  // For non-explorers, fetch their own stories.
  // Explorers' stories are fetched within the UserStoryExplorer component.
  if (isExplorer.value) {
    isLoadingStories.value = false;
    return;
  }
  isLoadingStories.value = true;
  message.value = '';
  try {
    stories.value = await meService.getMyStories();
  } catch (error) {
    if (error.response && error.response.status === 401) {
      // Unauthorized, likely token expired or invalid
      authStore.logout();
    } else {
      message.value = 'Failed to fetch stories.';
      console.error('Error fetching stories:', error);
    }
  } finally {
    isLoadingStories.value = false;
  }
};

const fetchAssessmentReviews = async () => {
  if (isExplorer.value) {
    isLoadingReviews.value = false;
    return;
  }
  isLoadingReviews.value = true;
  try {
    assessmentReviews.value = await assessmentReviewsService.getStoryAssessmentReviews();
  } catch (error) {
    if (error.response && error.response.status === 401) {
      authStore.logout();
    } else {
      // Silently fail or set a different message variable if you don't want to overwrite the stories message
      console.error('Error fetching assessment reviews:', error);
    }
  } finally {
    isLoadingReviews.value = false;
  }
};

watch(
  user,
  (currentUser) => {
    // We only fetch data here if the user is NOT an explorer.
    if (currentUser && !isExplorer.value) {
      fetchStories();
      fetchAssessmentReviews();
    } else {
      stories.value = [];
    }
  },
  { immediate: true }
);

const formatDate = (dateString) => {
  if (!dateString) return 'N/A';
  // Using toLocaleString for a user-friendly date format
  return new Date(dateString).toLocaleString();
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

const handleEditStory = (story) => {
  editingStory.value = story;
  showStoryEditModal.value = true;
};

const handleCloseStoryEditModal = () => {
  showStoryEditModal.value = false;
  editingStory.value = null;
};

const handleStoryUpdated = (updatedStory) => {
  const index = stories.value.findIndex((s) => s.id === updatedStory.id);
  if (index !== -1) {
    stories.value[index] = updatedStory;
  }
  handleCloseStoryEditModal();
  message.value = 'Story updated successfully.';
  setTimeout(() => {
    if (message.value === 'Story updated successfully.') message.value = '';
  }, 3000);
};

const handleGoToQuestions = (submissionId) => {
  router.push({ name: 'submission-questions', params: { id: submissionId } });
};

const handleReviewAssessment = ({ reviewId, storyText }) => {
  router.push({ name: 'assessment-review', params: { reviewId }, state: { storyText } });
};

const handleDeleteStory = async (storyId) => {
  if (!confirm('Are you sure you want to delete this story? This action cannot be undone.')) {
    return;
  }

  try {
    await meService.deleteSubmission(storyId);
    stories.value = stories.value.filter(
      (story) => story.id !== storyId
    );
    message.value = 'Story deleted successfully.';
    setTimeout(() => {
      if (message.value === 'Story deleted successfully.') {
        message.value = '';
      }
    }, 3000);
  } catch (error) {
    if (error.response && error.response.status === 401) {
      authStore.logout();
    } else {
      message.value = 'Failed to delete story.';
      console.error('Error deleting story:', error);
    }
  }
};
</script>

<style scoped>
.profile-details p {
  margin: 0.5rem 0;
  font-size: 1.1rem;
}
</style>