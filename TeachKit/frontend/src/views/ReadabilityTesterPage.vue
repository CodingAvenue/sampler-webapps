<script setup>
import { ref, computed } from 'vue';
import { RouterLink } from 'vue-router';
import readabilityService from '@/services/readability';
import { useAuthStore } from '@/stores/auth';

const textInput = ref('');
const authStore = useAuthStore();
const scores = ref(null);
const message = ref('');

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
  gunning_fog_index: {  
    name: 'Gunning Fog Index',
    explanation: 'Estimates the years of formal education needed to understand the text on a first reading. Lower is better.',
    scale: [0, 20],
    inverted: true,
  },
  smog_grade_level: {
    name: 'SMOG Index',
    explanation: 'Estimates the years of education needed to understand a piece of writing. Lower is better.',
    scale: [0, 20],
    inverted: true,
  },
  coleman_liau_index: {
    name: 'Coleman-Liau Index',
    explanation: 'A readability test that gauges the understandability of a text. Lower is better.',
    scale: [0, 20],
    inverted: true,
  },
  automated_readability_index: {
    name: 'Automated Readability Index',
    explanation: 'Approximates the U.S. grade level needed to comprehend the text. Lower is better.',
    scale: [0, 18],
    inverted: true,
  },
};

const processedScores = computed(() => {
  if (!scores.value) return [];

  return Object.entries(scores.value).map(([key, value]) => {
    const info = scoreInfo[key];
    const name = info ? info.name : key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
    const explanation = info ? info.explanation : 'No explanation available for this score.';
    const tooltip = `${explanation}\nActual Score: ${value.toFixed(2)}`;

    let percentage = null;
    if (info) {
      const [min, max] = info.scale;
      let p = max - min === 0 ? (value >= min ? 100 : 0) : ((value - min) / (max - min)) * 100;
      p = Math.max(0, Math.min(100, p));
      if (info.inverted) {
        p = 100 - p;
      }
      percentage = p;
    }

    return {
      key,
      name,
      percentage,
      tooltip,
      originalScore: value.toFixed(2),
    };
  });
});

const isSubmitDisabled = computed(() => {
  return textInput.value.trim().length < 100;
});

const handleTest = async () => {
  if (isSubmitDisabled.value) {
    message.value = 'Please enter at least 100 characters to create a submission and test readability.';
    return;
  }
  message.value = 'Calculating scores...';
  scores.value = null;

  try {
    const response = await readabilityService.getReadabilityScore(textInput.value);
    scores.value = response.scores;
    message.value = response.message;
  } catch (error) {
    if (error.response && error.response.status === 401) {
      authStore.logout();
    } else {
      message.value = 'Failed to get scores. Please try again.';
    }
  }
};

const handleReset = () => {
  textInput.value = '';
  scores.value = null;
  message.value = '';
};
</script>

<template>
  <div class="container">
    <h2>Submission Creator & Readability Tester</h2>
    <div class="form-group">
      <label for="text-input">Enter text to analyze:</label>
      <textarea id="text-input" v-model="textInput" rows="10" placeholder="Enter at least 100 characters of text to analyze..." :disabled="!!scores"></textarea>
    </div>

    <div v-if="!scores" class="action-buttons">
      <button class="create-and-test-btn" @click="handleTest" :disabled="isSubmitDisabled">
        Create Submission & Test Readability
      </button>  
      <RouterLink to="/profile" class="btn">View Submissions in Profile</RouterLink>
    </div>
    <div v-else class="action-buttons">
      <button class="btn" @click="handleReset">Create Another Submission</button>
      <RouterLink to="/profile" class="btn">View Submissions in Profile</RouterLink>
    </div>

    <div v-if="scores" class="results-container">
      <h3>Results:</h3>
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

    <p v-if="message" class="status-message">{{ message }}</p>
  </div>
</template>

<style scoped>
.action-buttons {
  display: flex;
  gap: 1rem;
}

.results-container {
  margin-top: 2rem;
}

.scores-list {
  list-style: none;
  padding: 0;
  margin-top: 1rem;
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

.create-and-test-btn {
  font-size: 1.2rem;
  padding: 10px 20px;
}

.action-buttons .btn {
  font-size: 1rem;
  padding: 10px 20px;
}

.create-and-test-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
</style>
