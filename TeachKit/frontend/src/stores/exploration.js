import { ref } from 'vue';
import { defineStore } from 'pinia';

export const useExplorationStore = defineStore('exploration', () => {
  const storyForReview = ref(null);
  const assessmentForReview = ref(null);

  function setReviewData(story, assessment) {
    storyForReview.value = story;
    assessmentForReview.value = assessment;
  }

  function clearReviewData() {
    storyForReview.value = null;
    assessmentForReview.value = null;
  }

  return { storyForReview, assessmentForReview, setReviewData, clearReviewData };
});