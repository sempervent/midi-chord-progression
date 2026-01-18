<template>
  <div class="chord-editor">
    <h3>Edit Chord</h3>
    <div class="form-group">
      <label>Root</label>
      <select v-model="localChord.root" @change="updateChord">
        <option v-for="note in notes" :key="note" :value="note">{{ note }}</option>
      </select>
    </div>
    <div class="form-group">
      <label>Quality</label>
      <select v-model="localChord.quality" @change="updateChord">
        <option
          v-for="quality in metaStore.chordQualities"
          :key="quality.value"
          :value="quality.value"
        >
          {{ quality.display }}
        </option>
      </select>
    </div>
    <div class="form-group">
      <label>Extensions</label>
      <input
        v-model="localChord.extensions"
        @input="updateChord"
        placeholder="7, maj7, 9, etc."
      />
    </div>
    <div class="form-group">
      <label>Bass Note</label>
      <select v-model="localChord.bass_note" @change="updateChord">
        <option :value="null">None</option>
        <option v-for="note in notes" :key="note" :value="note">{{ note }}</option>
      </select>
    </div>
    <div class="form-group">
      <label>Voicing Notes (comma-separated)</label>
      <input
        :value="voicingNotes"
        @input="updateVoicing"
        placeholder="C4, E4, G4, B4"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, computed, onMounted } from 'vue'
import { useMetaStore } from '@/stores/meta'

const props = defineProps<{
  event: any
}>()

const emit = defineEmits<{
  update: [event: any]
}>()

const notes = ['C', 'C#', 'Db', 'D', 'D#', 'Eb', 'E', 'F', 'F#', 'Gb', 'G', 'G#', 'Ab', 'A', 'A#', 'Bb', 'B']
const metaStore = useMetaStore()

onMounted(() => {
  metaStore.fetchChordQualities()
})

const localChord = ref({
  root: props.event.chord.root,
  quality: props.event.chord.quality,
  extensions: props.event.chord.extensions || '',
  bass_note: props.event.chord.bass_note || null
})

const voicingNotes = computed(() => {
  return props.event.voicing?.notes?.join(', ') || ''
})

watch(() => props.event, (newEvent) => {
  localChord.value = {
    root: newEvent.chord.root,
    quality: newEvent.chord.quality,
    extensions: newEvent.chord.extensions || '',
    bass_note: newEvent.chord.bass_note || null
  }
}, { deep: true })

function updateChord() {
  emit('update', {
    ...props.event,
    chord: {
      ...props.event.chord,
      ...localChord.value
    }
  })
}

function updateVoicing(event: Event) {
  const value = (event.target as HTMLInputElement).value
  const notes = value.split(',').map(n => n.trim()).filter(n => n)
  emit('update', {
    ...props.event,
    voicing: {
      notes: notes.length > 0 ? notes : null
    }
  })
}
</script>

<style scoped>
.chord-editor {
  padding: 1rem;
}

.chord-editor h3 {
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
</style>

