<template>
  <div class="modal-overlay" @click.self="$emit('close')">
    <div class="modal-content">
      <button class="close-button" @click="$emit('close')">&times;</button>
      <h2>Readability Tester</h2>
      <p>
        Paste your text below to get an idea of its readability score. This is a limited preview for unauthenticated users.
      </p>
      <textarea
        v-model="textInput"
        class="text-input"
        rows="10"
        placeholder="Enter text here..."
        :disabled="isLoading"
      ></textarea>
      <button @click="handleAnalyze" class="analyze-button" :disabled="isLoading">
        {{ isLoading ? 'Analyzing...' : 'Analyze' }}
      </button>

      <div v-if="message && !scores" class="status-message">{{ message }}</div>

      <div v-if="scores" class="results-container">
        <p v-if="message" class="status-message">{{ message }}</p>
        <ul class="scores-list">
          <li v-for="score in processedScores" :key="score.key">
            <div class="score-item" :title="score.tooltip">
              <div class="score-header">
                <label>{{ score.name }}</label>
                <span v-if="score.percentage !== null" class="percentage-display">{{ Math.round(score.percentage) }}%</span>
              </div>
              <div v-if="score.percentage !== null" class="progress-bar-container">
                <div class="progress-bar" :style="{ width: score.percentage + '%' }"></div>
              </div>
              <div v-else>
                <strong>{{ score.originalScore }}</strong> (Visualization not available)
              </div>
            </div>
          </li>
        </ul>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue';
import readabilityService from '@/services/readability';

defineEmits(['close']);

const textInput = ref('');
const scores = ref(null);
const message = ref('');
const isLoading = ref(false);

const scoreInfo = {
  flesch_reading_ease: {
    name: 'Flesch Reading Ease',
    explanation: 'Rates text on a 100-point scale. Higher scores indicate easier readability. 90-100 is very easy, 0-30 is very difficult.',
    scale: [0, 100],
    inverted: false,
  },
  flesch_kincaid_grade: {
    name: 'Flesch-Kincaid Grade',
    explanation: 'Represents the US grade level of education required to understand the text. Lower is better.',
    scale: [0, 18],
    inverted: true,
  },
};

const processedScores = computed(() => {
  if (!scores.value) return [];

  return Object.entries(scores.value)
    .filter(([key]) => key in scoreInfo)
    .map(([key, value]) => {
      const info = scoreInfo[key];
      const name = info.name;
      const explanation = info.explanation;
      const tooltip = `${explanation}\nActual Score: ${value.toFixed(2)}`;

      const [min, max] = info.scale;
      let p = max - min === 0 ? (value >= min ? 100 : 0) : ((value - min) / (max - min)) * 100;
      p = Math.max(0, Math.min(100, p));
      if (info.inverted) {
        p = 100 - p;
      }
      const percentage = p;

      return {
        key,
        name,
        percentage,
        tooltip,
        originalScore: value.toFixed(2),
      };
    });
});

const handleAnalyze = async () => {
  if (!textInput.value.trim()) {
    message.value = 'Please enter some text to analyze.';
    scores.value = null;
    return;
  }
  isLoading.value = true;
  message.value = 'Analyzing...';
  scores.value = null;

  try {
    const scoresResponse = await readabilityService.sampleReadabilityScore(textInput.value);
    scores.value = scoresResponse;
    message.value = 'Analysis complete. For a full analysis, please log in.';
  } catch (error) {
    message.value = 'An error occurred during analysis. Please try again.';
    scores.value = null;
  } finally {
    isLoading.value = false;
  }
};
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
  display: flex;
  flex-direction: column;
  gap: var(--spacing-4);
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

.modal-content h2 {
  margin-top: 0;
  margin-bottom: 0;
}

.modal-content p {
  margin: 0;
}

.text-input {
  width: 100%;
  padding: var(--spacing-3);
  border-radius: var(--border-radius);
  border: 1px solid var(--color-border);
  resize: vertical;
}

.analyze-button {
  width: 100%;
}

.results-container {
  margin-top: var(--spacing-2);
  max-height: 30vh;
  overflow-y: auto;
  padding-right: var(--spacing-2);
}

.scores-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.score-item {
  margin-bottom: 1.5rem;
  cursor: help;
}

.score-header {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  margin-bottom: 0.5rem;
}

.percentage-display {
  font-weight: bold;
}

.score-item label {
  font-weight: 600;
}

.progress-bar-container {
  width: 100%;
  background-color: #eee;
  border-radius: var(--border-radius);
  height: 24px;
  overflow: hidden;
}

.progress-bar {
  height: 100%;
  background-color: var(--color-primary);
  transition: width 0.5s ease-in-out;
}

.status-message {
  text-align: center;
  margin-top: 0;
  margin-bottom: var(--spacing-3);
}
</style>