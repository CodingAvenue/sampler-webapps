<template>
  <div class="container">
    <!-- User Profile Details -->
    <div class="profile-header">
      <h2 v-if="user">Hello {{user.username}}!</h2>
      <button v-if="user" @click="showSettingsModal = true" class="btn">User Settings</button>
    </div>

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
        @assign-groups="handleAssignGroups"
        @edit-story="handleEditStory"
        @go-to-questions="handleGoToQuestions"
        @delete-story="handleDeleteStory"
        @toggle-public="handleTogglePublic"
      />
      <UserAssessmentReviews v-if="user.role !== 'explorer'"
        :reviews="assessmentReviews"
        :is-loading="isLoadingReviews"
        @review-assessment="handleReviewAssessment"
      />
      <UserGroups v-if="user.role !== 'explorer'"
        :groups="userGroups"
        :is-loading="isLoadingGroups"
        :message="groupsMessage"
        @delete-group="handleDeleteGroup"
        @edit-group="handleEditGroup"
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

    <StoryAssignGroupsModal
      v-if="showAssignGroupsModal && storyToAssignGroups"
      :story="storyToAssignGroups"
      @close="handleCloseAssignGroupsModal"
      @groups-updated="handleGroupsUpdated"
    />

    <UserSettingsModal
      v-if="showSettingsModal && user"
      :user="user"
      @close="showSettingsModal = false"
      @user-updated="handleSettingsUpdated"
    />
  </div>
</template>

<script setup>
import { ref, watch, computed } from 'vue';
import { storeToRefs } from 'pinia';
import meService from '@/services/me';
import assessmentReviewsService from '@/services/assessmentReviews';
import groupsService from '@/services/groups';
import { useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import UserStories from '@/components/UserStories.vue';
import UserStoryExplorer from '@/components/UserStoryExplorer.vue';
import UserGroups from '@/components/UserGroups.vue';
import UserAssessmentReviews from '@/components/UserAssessmentReviews.vue';
import StoryEditModal from '@/components/StoryEditModal.vue';
import UserSettingsModal from '@/components/UserSettingsModal.vue';
import StoryAssignGroupsModal from '@/components/StoryAssignGroupsModal.vue';

const authStore = useAuthStore();
const { user } = storeToRefs(authStore);
const router = useRouter();

const stories = ref([]);
const userGroups = ref([]);
const message = ref('');
const groupsMessage = ref('');
const assessmentReviews = ref([]);
const isLoadingStories = ref(true);
const isLoadingGroups = ref(true);
const isLoadingReviews = ref(true);
const showStoryEditModal = ref(false);
const editingStory = ref(null);
const showAssignGroupsModal = ref(false);
const storyToAssignGroups = ref(null);
const showSettingsModal = ref(false);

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

const fetchUserGroups = async () => {
  if (isExplorer.value) {
    isLoadingGroups.value = false;
    return;
  }
  isLoadingGroups.value = true;
  groupsMessage.value = '';
  try {
    userGroups.value = await groupsService.getMyGroups();
  } catch (error) {
    if (error.response && error.response.status === 401) {
      authStore.logout();
    } else if (error.response?.status !== 404) { // 404 can mean no groups, which is not an error state
      groupsMessage.value = 'Failed to fetch user groups.';
      console.error('Error fetching user groups:', error);
    }
  } finally {
    isLoadingGroups.value = false;
  }
};

watch(
  user,
  (currentUser) => {
    if (currentUser && !isExplorer.value) {
      fetchStories();
      fetchAssessmentReviews();
      fetchUserGroups();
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

const handleSettingsUpdated = () => {
  // Log user out after a short delay to allow them to see the success message.
  setTimeout(() => {
    showSettingsModal.value = false;
    authStore.logout();
  }, 1500);
};

const handleAssignGroups = (story) => {
  storyToAssignGroups.value = story;
  showAssignGroupsModal.value = true;
};

const handleCloseAssignGroupsModal = () => {
  showAssignGroupsModal.value = false;
  storyToAssignGroups.value = null;
};

const handleGroupsUpdated = (updatedStory) => {
  const index = stories.value.findIndex((s) => s.id === updatedStory.id);
  if (index !== -1) {
    stories.value[index] = updatedStory;
  }
  handleCloseAssignGroupsModal();
  message.value = 'Group assignments updated successfully.';
  setTimeout(() => {
    if (message.value === 'Group assignments updated successfully.') message.value = '';
  }, 3000);
};

const handleTogglePublic = async (storyToToggle) => {
  const originalPublicState = storyToToggle.is_public;
  // Optimistically update the UI
  storyToToggle.is_public = !storyToToggle.is_public;

  try {
    const updatedStory = await meService.toggleStoryPublic(storyToToggle.id);
    // Find the story in the main array and update it with the response
    const index = stories.value.findIndex((s) => s.id === updatedStory.id);
    if (index !== -1) {
      stories.value[index].is_public = updatedStory.is_public;
    }
    message.value = `Story is now ${updatedStory.is_public ? 'public' : 'private'}.`;
    setTimeout(() => {
      if (message.value.startsWith('Story is now')) message.value = '';
    }, 3000);
  } catch (error) {
    // Revert on error
    storyToToggle.is_public = originalPublicState;
    message.value = 'Failed to update public status. Story may have explorers.';
    console.error('Failed to toggle public status:', error);
  }
};

const handleGoToQuestions = (submissionId) => {
  router.push({ name: 'submission-questions', params: { id: submissionId } });
};

const handleReviewAssessment = ({ reviewId, storyText, completed = false}) => {
  console.log(reviewId, storyText, completed);
  router.push({ name: 'assessment-review', params: { reviewId }, state: { storyText , completed } });
};

const handleDeleteStory = async (storyId) => {
  if (!confirm('Are you sure you want to delete this story? This action cannot be undone.')) {
    return;
  }

  try {
    await meService.deleteStory(storyId);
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

const handleEditGroup = (groupId) => {
  router.push({ name: 'group-edit', params: { id: groupId } });
};

const handleDeleteGroup = async (groupId) => {
  if (!confirm('Are you sure you want to delete this group?')) {
    return;
  }

  try {
    await groupsService.deleteGroup(groupId);
    userGroups.value = userGroups.value.filter((group) => group.id !== groupId);
    groupsMessage.value = 'Group deleted successfully.';
  } catch (error) {
    if (error.response && error.response.status === 401) {
      authStore.logout();
    } else {
      groupsMessage.value = 'Failed to delete group.';
    }
  }
};

</script>

<style scoped>
.profile-details p {
  margin: 0.5rem 0;
  font-size: 1.1rem;
}
.profile-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
}
</style>