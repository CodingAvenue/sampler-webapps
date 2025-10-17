<template>
  <div class="stories-section">
    <div class="stories-header">
      <h3>Explore Stories</h3>
    </div>
    <div v-if="isLoading" class="loading-message">
      <p>Loading stories for exploration...</p>
    </div>
    <div v-else-if="stories.length > 0">
      <p v-if="message" class="status-message">{{ message }}</p>
      <div v-if="stories.length > 0">
        <table>
          <thead>
            <tr>
              <th>Actions</th>
              <th colspan="2">Text</th>
              <th>Access</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="story in stories" :key="story.id">
              <td>
                <div class="action-buttons">
                  <button
                    @click="handleExploration(story.id)"
                    class="btn"
                    :class="getButtonClass(story.id)"
                    :title="getButtonTitle(story.id)"
                    :disabled="isExploreButtonDisabled(story.id)"
                  >
                    {{ getButtonText(story.id) }}
                  </button>
                  <button
                    v-if="shouldShowFinalizeButton(story.id)"
                    @click="handleFinalize(story.id)"
                    class="btn btn-secondary"
                    :title="getFinalizeButtonTitle(story.id)"
                  >{{ getFinalizeButtonText(story.id) }}</button>
                  <button
                    v-if="storyAssessments.has(story.id)"
                    @click="handleDeleteAssessment(story.id)"
                    class="icon-btn delete-icon-btn align-right"
                    title="Delete your exploration progress for this story"
                  ><DeleteIcon /></button>
                </div>
              </td>
              <td colspan="2" class="text-content-cell" :title="story.text_content">
                {{ truncateText(story.text_content) }}
              </td>
              <td>
                <span v-if="story.is_public" class="access-tag public-tag">
                  Public
                </span>
                <div v-else class="group-tags">
                  <span v-for="group in story.groups" :key="group.id" class="access-tag group-tag" :title="group.name">
                    {{ group.name }}
                  </span>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <p v-else-if="!message && stories.length === 0">No stories available for exploration yet.</p>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue';
import { useRouter } from 'vue-router';
import storiesService from '@/services/stories';
import meService from '@/services/me';
import assessmentsService from '@/services/assessments';
import { useExplorationStore } from '@/stores/exploration';
import DeleteIcon from '@/components/icons/DeleteIcon.vue';

const router = useRouter();
const stories = ref([]);
const assessments = ref([]);
const isLoading = ref(true);
const message = ref('');
const storyQuestions = ref(new Map());
const questionTypes = ref(new Map());
const explorationStore = useExplorationStore();

onMounted(async () => {
  try {
    // Fetch public stories, shared stories, and existing assessments concurrently
    const [publicStoriesData, sharedStoriesData, assessmentsData] = await Promise.all([
      storiesService.getPublicStories(),
      meService.getStoriesSharedWithMe(),
      assessmentsService.getAssessments('all'), // Fetch open assessments to show "Continue"
    ]);

    // Combine and deduplicate stories
    const storyMap = new Map();
    [...publicStoriesData, ...sharedStoriesData].forEach(story => {
      storyMap.set(story.id, story);
    });
    const storiesData = Array.from(storyMap.values());

    for (const story of storiesData) {
      let questions;
      if (story.is_public) {
        questions = await storiesService.getPublicStoryQuestions(story.id);
      } else {
        questions = await meService.getStoryQuestions(story.id);
      }
      storyQuestions.value.set(story.id, questions || []);
      questionTypes.value.set(story.id, (questions || []).map(q => q.question_type));
    }

    stories.value = storiesData;
    assessments.value = assessmentsData;
  } catch (error) {
    console.error('Failed to fetch stories for exploration:', error);
    message.value = 'Could not load stories for exploration.';
  } finally {
    isLoading.value = false;
  }
});

const storyAssessments = computed(() => {
  return new Map(assessments.value.map(assessment => [assessment.story_id, assessment]));
});

const getButtonText = (storyId) => {
  const assessment = storyAssessments.value.get(storyId);
  if (assessment?.completed_at) {
    if (assessment.reviews && assessment.reviews.length > 0 && assessment.reviews[0].is_pending === false) {
      return 'Check Reviews';
    }
    return 'Completed';
  }
  if (assessment) return 'Continue Exploring';
  return 'Explore';
};

const getButtonTitle = (storyId) => {
  const assessment = storyAssessments.value.get(storyId);
  if (assessment?.completed_at) {
    if (assessment.reviews && assessment.reviews.length > 0 && assessment.reviews[0].is_pending === false) {
      return 'Check the reviews for your completed assessment.';
    }
    return 'You have already completed the assessment for this story.';
  }
  if (assessment) return 'Continue your assessment for this story';
  return 'Start a new assessment for this story';
};

const getButtonClass = (storyId) => {
  const assessment = storyAssessments.value.get(storyId);
  if (assessment?.completed_at) {
    if (assessment.reviews?.[0]?.is_pending === false) {
      return 'btn-primary'; // Blue for "Check Reviews"
    }
    return 'btn-completed'; // Green for "Completed"
  }
  return '';
};

const isExploreButtonDisabled = (storyId) => {
  const assessment = storyAssessments.value.get(storyId);
  // Disable if the assessment is completed, but NOT if there are reviews to check.
  if (assessment?.completed_at) {
    if (assessment.reviews?.[0]?.is_pending === false) {
      return false; // Don't disable "Check Reviews"
    }
    return true; // Disable "Completed"
  }
  return false;
};

const getFinalizeButtonText = (storyId) => {
  const types = questionTypes.value.get(storyId) || [];
  if (types.includes('short_answer')) {
    return 'Finalize And Request For Review';
  }
  return 'Finalize And Request Score';
};

const getFinalizeButtonTitle = (storyId) => {
  const types = questionTypes.value.get(storyId) || [];
  if (types.includes('short_answer')) {
    return 'Finalize your answers. A review will be requested.';
  }
  return 'Finalize your answers and get your score.';
};

const shouldShowFinalizeButton = (storyId) => {
  const assessment = storyAssessments.value.get(storyId);
  // Show finalize button only if an assessment exists and it's not completed.
  return assessment && !assessment.completed_at;
};

const handleExploration = async (storyId) => {
  const story = stories.value.find(s => s.id === storyId);
  if (!story) {
    message.value = 'Story not found.';
    return;
  }

  const assessment = storyAssessments.value.get(storyId);
  // If the button is "Check Reviews", it implies a completed assessment exists.
  if (assessment?.completed_at && assessment.reviews?.[0]?.is_pending === false) {
    explorationStore.setReviewData(story, assessment);
    // The exploration page already handles showing submitted answers, so we can reuse it.
    router.push({ name: 'story-exploration', params: { id: storyId, assessmentId: assessment.id }, query: { is_public: story.is_public } });
    return;
  }
  const questions = storyQuestions.value.get(storyId);
  if (!questions || questions.length === 0) {
    message.value = 'This story has no questions and cannot be explored yet.';
    return;
  }
  message.value = ''; // Clear previous messages

  try {
    let assessmentId;
    if (storyAssessments.value.has(storyId)) {
      // An open assessment already exists, use its ID
      assessmentId = storyAssessments.value.get(storyId).id;
    } else {
      // No open assessment, create a new one
      const newAssessment = await assessmentsService.createAssessment(storyId);
      assessmentId = newAssessment.id;
    }

    router.push({
      name: 'story-exploration',
      params: { id: storyId, assessmentId: assessmentId },
      query: { is_public: story.is_public }
    });
  } catch (error) {
    console.error('Failed to start or continue exploration:', error);
    message.value = 'Could not start exploration. Please try again.';
  }
};

const handleFinalize = async (storyId) => {
  const assessment = storyAssessments.value.get(storyId);
  if (!assessment) return;

  if (!confirm('Are you sure you want to finalize this assessment? This action cannot be undone.')) {
    return;
  }

  try {
    const completedAssessment = await assessmentsService.completeAssessment(assessment.id);
    // Instead of re-fetching, find and update the assessment in the local state.
    const index = assessments.value.findIndex(a => a.id === assessment.id);
    if (index !== -1) {
      assessments.value[index] = completedAssessment;
    }

    message.value = 'Assessment finalized successfully!';
  } catch (error) {
    console.error('Failed to finalize assessment:', error);
    message.value = 'Could not finalize the assessment. Please try again.';
  }
};

const handleDeleteAssessment = async (storyId) => {
  const assessment = storyAssessments.value.get(storyId);
  if (!assessment) return;

  if (!confirm('Are you sure you want to delete this exploration progress? This will remove your existing answers and cannot be undone.')) {
    return;
  }

  try {
    await assessmentsService.deleteAssessment(assessment.id);
    // Remove the assessment from the local state to update the UI.
    assessments.value = assessments.value.filter(a => a.id !== assessment.id);
    message.value = 'Exploration progress deleted successfully.';
  } catch (error) {
    console.error('Failed to delete assessment:', error);
    message.value = 'Could not delete the exploration progress. Please try again.';
  }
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
.btn-secondary {
  background-color: #6c757d;
  color: white;
}
.btn-primary {
  background-color: var(--color-primary);
  color: white;
}
.btn-completed {
  background-color: #5cb85c;
  color: white;
  cursor: not-allowed;
  opacity: 0.8;
}
.btn-danger {
  background-color: #d9534f;
  color: white;
}
.icon-btn { background: none; border: none; cursor: pointer; padding: 5px; color: var(--color-text); transition: color 0.2s; display: flex; align-items: center; }
.icon-btn:hover { color: var(--color-primary); }
.delete-icon-btn { color: #d9534f; }
.delete-icon-btn:hover { color: #c9302c; }
.align-right {
  margin-left: auto;
}

.access-tag {
  padding: 2px 6px;
  border-radius: var(--border-radius);
  font-size: 0.8rem;
  white-space: nowrap;
  display: inline-block;
  text-align: center;
}
.public-tag {
  background-color: #5cb85c;
  color: white;
}
.group-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}
.group-tag {
  background-color: #e9ecef;
  color: #495057;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 150px;
  display: inline-block;
}
</style>