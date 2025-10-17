<template>
  <div class="modal-backdrop" @click.self="$emit('close')">
    <div class="modal-content">
      <div class="modal-header">
        <h3>Complete Review</h3>
        <button class="close-btn" @click="$emit('close')">&times;</button>
      </div>
      <div class="modal-body">
        <p>Please provide your final review comments below. Once completed, this review will be finalized and cannot be edited further.</p>
        <textarea
          v-model="reviewText"
          rows="5"
          class="review-textarea"
          placeholder="Enter your overall review comments here..."
        ></textarea>
        <p v-if="errorMessage" class="error-message">{{ errorMessage }}</p>
      </div>
      <div class="modal-footer">
        <button class="btn btn-secondary" @click="$emit('close')" :disabled="isSaving">Cancel</button>
        <button :class="['btn', props.completed ? 'btn-danger' : 'btn-primary']" @click="handleSave" :disabled="isSaving || !reviewText.trim()">
          {{ isSaving ? 'Saving...' : (props.completed ? 'Complete Revision and Save' : 'Complete and Save') }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';

const props = defineProps({
  isSaving: {
    type: Boolean,
    default: false,
  },
  errorMessage: {
    type: String,
    default: '',
  },
  initialText: {
    type: String,
    default: '',
  },
  completed: {
    type: Boolean,
    default: false,
  }
});

const emit = defineEmits(['close', 'save']);

const reviewText = ref(props.initialText);

const handleSave = () => {
  if (reviewText.value.trim()) {
    emit('save', reviewText.value);
  }
};
</script>

<style scoped>
.modal-backdrop { position: fixed; top: 0; left: 0; width: 100%; height: 100%; background-color: rgba(0, 0, 0, 0.6); display: flex; justify-content: center; align-items: center; z-index: 1000; }
.modal-content { background-color: white; padding: 2rem; border-radius: var(--border-radius); width: 90%; max-width: 500px; box-shadow: 0 5px 15px rgba(0,0,0,0.3); }
.modal-header { display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #eee; padding-bottom: 1rem; margin-bottom: 1rem; }
.modal-header h3 { margin: 0; }
.close-btn { background: none; border: none; font-size: 1.5rem; cursor: pointer; }
.modal-body .review-textarea { width: 100%; padding: 8px; border: 1px solid #ccc; border-radius: var(--border-radius); font-size: 1rem; margin-top: 1rem; resize: vertical; }
.modal-footer { display: flex; justify-content: flex-end; gap: 1rem; border-top: 1px solid #eee; padding-top: 1rem; margin-top: 1rem; }
.error-message { color: #d9534f; margin-top: 0.5rem; }
.btn-danger {
  background-color: #d9534f;
  border-color: #d9534f;
}
</style>