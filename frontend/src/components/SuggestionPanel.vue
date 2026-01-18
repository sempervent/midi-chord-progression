<template>
  <div class="suggestion-panel">
    <h3>Suggestions</h3>
    <div class="seed-control">
      <label>Seed (for determinism):</label>
      <input
        type="number"
        :value="seed || ''"
        @input="handleSeedInput"
        placeholder="Auto"
        class="seed-input"
      />
    </div>
    <button @click="fetchSuggestions" :disabled="loading || !props.keySignature" class="refresh-btn">
      {{ loading ? 'Loading...' : 'Refresh' }}
    </button>
    <div v-if="!props.keySignature" class="warning-box">
      <p>⚠️ Key signature must be set in Project Settings before suggestions can be generated.</p>
    </div>
    <div v-else-if="suggestions.length > 0" class="suggestions-list">
      <div
        v-for="(suggestion, index) in suggestions"
        :key="index"
        class="suggestion-item"
        @click="$emit('apply-suggestion', suggestion.chord)"
      >
        <div class="chord-display">
          {{ getChordSymbol(suggestion.chord) }}
        </div>
        <div class="explanation">{{ suggestion.explanation }}</div>
        <div class="score">Score: {{ suggestion.score.toFixed(2) }}</div>
      </div>
    </div>
    <div v-else-if="!loading" class="empty">
      Click "Refresh" to get suggestions
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import api from '@/services/api'

const props = defineProps<{
  projectId: string
  currentEventId: string | null
  seed: number | null
  keySignature?: string
}>()

const emit = defineEmits<{
  'apply-suggestion': [chord: any]
  'seed-change': [seed: number | null]
}>()

const suggestions = ref<any[]>([])
const loading = ref(false)

function getChordSymbol(chord: any) {
  let symbol = chord.root
  if (chord.quality === 'min') {
    symbol += 'm'
  } else if (chord.quality === 'dim') {
    symbol += '°'
  } else if (chord.quality === 'aug') {
    symbol += '+'
  }
  if (chord.extensions) {
    symbol += chord.extensions
  }
  return symbol
}

function handleSeedInput(event: Event) {
  const value = (event.target as HTMLInputElement).value
  const seed = value ? parseInt(value) : null
  emit('seed-change', seed)
}

async function fetchSuggestions() {
  if (!props.keySignature) {
    return
  }
  loading.value = true
  try {
    const response = await api.post(`/projects/${props.projectId}/suggestions/next`, {
      current_event_id: props.currentEventId,
      seed: props.seed,
      constraints: null
    })
    suggestions.value = response.data
  } catch (error: any) {
    console.error('Failed to fetch suggestions:', error)
    if (error.response?.status === 400) {
      // Key not set error - already handled by warning box
    }
  } finally {
    loading.value = false
  }
}

watch(() => props.currentEventId, () => {
  if (suggestions.value.length > 0) {
    fetchSuggestions()
  }
})
</script>

<style scoped>
.suggestion-panel {
  padding: 1rem;
  border-bottom: 1px solid #e0e0e0;
}

.suggestion-panel h3 {
  margin: 0 0 1rem 0;
  color: #333;
}

.seed-control {
  margin-bottom: 1rem;
}

.seed-control label {
  display: block;
  margin-bottom: 0.5rem;
  color: #666;
  font-size: 0.875rem;
}

.seed-input {
  width: 100%;
  padding: 0.5rem;
  border: 1px solid #ddd;
  border-radius: 4px;
}

.refresh-btn {
  width: 100%;
  padding: 0.75rem;
  background: #667eea;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  margin-bottom: 1rem;
}

.refresh-btn:hover:not(:disabled) {
  background: #5568d3;
}

.refresh-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.warning-box {
  padding: 1rem;
  background: #fff3cd;
  border: 1px solid #ffc107;
  border-radius: 4px;
  margin-bottom: 1rem;
}

.warning-box p {
  margin: 0;
  color: #856404;
  font-size: 0.875rem;
}

.suggestions-list {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.suggestion-item {
  padding: 0.75rem;
  background: #f5f5f5;
  border-radius: 4px;
  cursor: pointer;
  transition: background 0.2s;
}

.suggestion-item:hover {
  background: #e8eaf6;
}

.chord-display {
  font-size: 1.2rem;
  font-weight: 600;
  color: #333;
  margin-bottom: 0.25rem;
}

.explanation {
  font-size: 0.875rem;
  color: #666;
  margin-bottom: 0.25rem;
}

.score {
  font-size: 0.75rem;
  color: #999;
}

.empty {
  text-align: center;
  color: #999;
  padding: 2rem;
}
</style>

