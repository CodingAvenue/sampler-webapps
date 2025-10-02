<template>
  <div class="modal-overlay" @click.self="$emit('close')">
    <div class="modal-content">
      <button class="close-button" @click="$emit('close')">&times;</button>
      <h3>Question</h3>
      <div class="question-text">
        {{ question_text }}
      </div>
      <h3>Question Choices</h3>
      <div v-if="choices && choices.length > 0" class="choices-table-container">
        <table>
          <thead>
            <tr>
              <th>Correct</th>
              <th>Answer</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(choice, index) in choices" :key="index">
              <td class="correct-cell">
                <span v-if="index == correct_answer_index" title="Correct Answer">✔</span>
              </td>
              <td>{{ choice }}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <div v-else>
        <p>No choices available for this question.</p>
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  question_text: {
    type: String,
    required: true,
    default: '',
  },
  choices: {
    type: Array,
    required: true,
  },
  correct_answer_index: {
    type: Number,
    required: true,
  },
});

defineEmits(['close']);
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: rgba(0, 0, 0, 0.6);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.modal-content {
  background: var(--color-background);
  padding: var(--spacing-5);
  border-radius: var(--border-radius);
  box-shadow: var(--box-shadow);
  width: 90%;
  max-width: 600px;
  position: relative;
}

.close-button {
  position: absolute;
  top: var(--spacing-3);
  right: var(--spacing-3);
  background: none;
  border: none;
  font-size: 1.5rem;
  cursor: pointer;
  padding: 0;
  line-height: 1;
  color: var(--color-text);
}

.close-button:hover {
  color: var(--color-dark);
}

.question-text {
  padding-left: 20px;
  padding-bottom: 20px;
  font-style: italic;
  font-size: 1.2rem;
}

.choices-table-container {
  margin-top: 1rem;
  max-height: 60vh;
  overflow-y: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
}

.correct-cell {
  text-align: center;
  width: 80px;
  font-size: 1.2rem;
  color: #5cb85c;
}
</style>