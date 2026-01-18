<template>
  <div class="transport-controls">
    <button @click="$emit('play')" :disabled="isPlaying" class="play-btn">
      ▶ Play
    </button>
    <button @click="$emit('stop')" :disabled="!isPlaying" class="stop-btn">
      ⏹ Stop
    </button>
    <div class="tempo-control">
      <label>Tempo (BPM):</label>
      <input
        type="number"
        :value="tempo"
        @input="$emit('tempo-change', Number(($event.target as HTMLInputElement).value))"
        min="60"
        max="200"
        class="tempo-input"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
defineProps<{
  tempo: number
  isPlaying: boolean
}>()

defineEmits<{
  play: []
  stop: []
  tempoChange: [tempo: number]
}>()
</script>

<style scoped>
.transport-controls {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  background: white;
  border-radius: 8px;
  margin-bottom: 1rem;
}

.play-btn, .stop-btn {
  padding: 0.5rem 1rem;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 1rem;
}

.play-btn {
  background: #27ae60;
  color: white;
}

.play-btn:hover:not(:disabled) {
  background: #229954;
}

.stop-btn {
  background: #e74c3c;
  color: white;
}

.stop-btn:hover:not(:disabled) {
  background: #c0392b;
}

.play-btn:disabled, .stop-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.tempo-control {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-left: auto;
}

.tempo-control label {
  color: #666;
}

.tempo-input {
  width: 80px;
  padding: 0.5rem;
  border: 1px solid #ddd;
  border-radius: 4px;
}
</style>

