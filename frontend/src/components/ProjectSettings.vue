<template>
  <div class="project-settings">
    <h3>Project Settings</h3>
    <div class="form-group">
      <label>Key Signature</label>
      <select v-model="localKey" @change="updateKey" :disabled="loading">
        <option value="">Select Key...</option>
        <optgroup label="Major Keys">
          <option v-for="key in majorKeys" :key="key" :value="key">{{ key }}</option>
        </optgroup>
        <optgroup label="Minor Keys">
          <option v-for="key in minorKeys" :key="key" :value="key">{{ key }}</option>
        </optgroup>
      </select>
      <p v-if="!localKey" class="warning">Key must be set before suggestions can be generated</p>
    </div>
    <div class="form-group">
      <label>Time Signature</label>
      <div class="time-signature">
        <input
          v-model.number="timeSigNum"
          type="number"
          min="1"
          max="16"
          @change="updateTimeSignature"
          class="time-sig-input"
        />
        <span>/</span>
        <input
          v-model.number="timeSigDen"
          type="number"
          min="1"
          max="16"
          @change="updateTimeSignature"
          class="time-sig-input"
        />
      </div>
    </div>
    <div class="form-group">
      <label>Default Tempo (BPM)</label>
      <input
        v-model.number="defaultTempo"
        type="number"
        min="60"
        max="200"
        @change="updateTempo"
        class="tempo-input"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, onMounted } from 'vue'
import api from '@/services/api'

const props = defineProps<{
  projectId: string
  progression: any
}>()

const emit = defineEmits<{
  'update': []
}>()

const majorKeys = ['C', 'C#', 'Db', 'D', 'D#', 'Eb', 'E', 'F', 'F#', 'Gb', 'G', 'G#', 'Ab', 'A', 'A#', 'Bb', 'B']
const minorKeys = ['Am', 'A#m', 'Bbm', 'Bm', 'Cm', 'C#m', 'Dm', 'D#m', 'Ebm', 'Em', 'Fm', 'F#m', 'Gm', 'G#m', 'Abm']

const localKey = ref('')
const timeSigNum = ref(4)
const timeSigDen = ref(4)
const defaultTempo = ref(120)
const loading = ref(false)

watch(() => props.progression, (newProg) => {
  if (newProg) {
    localKey.value = newProg.key_signature || ''
    timeSigNum.value = newProg.time_signature_numerator || 4
    timeSigDen.value = newProg.time_signature_denominator || 4
    defaultTempo.value = newProg.default_tempo || 120
  }
}, { immediate: true })

async function updateKey() {
  if (!props.progression) return
  loading.value = true
  try {
    await api.patch(`/projects/${props.projectId}/progression`, {
      key_signature: localKey.value
    })
    emit('update')
  } catch (error) {
    console.error('Failed to update key:', error)
  } finally {
    loading.value = false
  }
}

async function updateTimeSignature() {
  if (!props.progression) return
  loading.value = true
  try {
    await api.patch(`/projects/${props.projectId}/progression`, {
      time_signature_numerator: timeSigNum.value,
      time_signature_denominator: timeSigDen.value
    })
    emit('update')
  } catch (error) {
    console.error('Failed to update time signature:', error)
  } finally {
    loading.value = false
  }
}

async function updateTempo() {
  if (!props.progression) return
  loading.value = true
  try {
    await api.patch(`/projects/${props.projectId}/progression`, {
      default_tempo: defaultTempo.value
    })
    emit('update')
  } catch (error) {
    console.error('Failed to update tempo:', error)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.project-settings {
  padding: 1rem;
  border-bottom: 1px solid #e0e0e0;
}

.project-settings h3 {
  margin: 0 0 1rem 0;
  color: #333;
}

.form-group {
  margin-bottom: 1rem;
}

.form-group label {
  display: block;
  margin-bottom: 0.5rem;
  color: #666;
  font-size: 0.875rem;
  font-weight: 500;
}

.form-group select,
.form-group input {
  width: 100%;
  padding: 0.5rem;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 1rem;
}

.time-signature {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.time-sig-input {
  width: 60px;
}

.tempo-input {
  width: 100px;
}

.warning {
  margin-top: 0.5rem;
  font-size: 0.75rem;
  color: #e74c3c;
}
</style>

