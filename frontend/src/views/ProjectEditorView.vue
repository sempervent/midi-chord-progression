<template>
  <div class="editor-container">
    <header class="header">
      <div class="header-left">
        <button @click="$router.push('/projects')" class="back-btn">← Back</button>
        <h1>{{ project?.name || 'Loading...' }}</h1>
      </div>
      <div class="header-actions">
        <button @click="showExportModal = true" class="export-btn">Export</button>
      </div>
    </header>
    <div v-if="loading" class="loading">Loading...</div>
    <div v-else class="editor-content">
      <div class="main-panel">
        <TransportControls
          :tempo="tempo"
          :is-playing="isPlaying"
          @play="handlePlay"
          @stop="handleStop"
          @tempo-change="handleTempoChange"
        />
        <TimelineEditor
          :events="events"
          :selected-event-id="selectedEventId"
          @select-event="handleSelectEvent"
          @update-event="handleUpdateEvent"
          @add-event="handleAddEvent"
          @reorder-events="handleReorderEvents"
        />
      </div>
      <div class="side-panel">
        <ProjectSettings
          :project-id="projectId"
          :progression="progression"
          @update="handleProgressionUpdate"
        />
        <SuggestionPanel
          :project-id="projectId"
          :current-event-id="selectedEventId"
          :seed="suggestionSeed"
          :key-signature="progression?.key_signature"
          @apply-suggestion="handleApplySuggestion"
          @seed-change="handleSeedChange"
        />
        <ChordEditor
          v-if="selectedEvent"
          :event="selectedEvent"
          @update="handleUpdateEvent"
        />
      </div>
    </div>
    <ExportModal
      v-if="showExportModal"
      :project-id="projectId"
      @close="showExportModal = false"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '@/services/api'
import { usePlaybackStore } from '@/stores/playback'
import TransportControls from '@/components/TransportControls.vue'
import TimelineEditor from '@/components/TimelineEditor.vue'
import SuggestionPanel from '@/components/SuggestionPanel.vue'
import ChordEditor from '@/components/ChordEditor.vue'
import ExportModal from '@/components/ExportModal.vue'
import ProjectSettings from '@/components/ProjectSettings.vue'

const route = useRoute()
const router = useRouter()
const playbackStore = usePlaybackStore()

const projectId = computed(() => route.params.id as string)
const project = ref<any>(null)
const progression = ref<any>(null)
const events = ref<any[]>([])
const loading = ref(true)
const selectedEventId = ref<string | null>(null)
const suggestionSeed = ref<number | null>(null)
const showExportModal = ref(false)
const tempo = ref(120)
const isPlaying = ref(false)

const selectedEvent = computed(() => {
  if (!selectedEventId.value) return null
  return events.value.find(e => e.id === selectedEventId.value) || null
})

async function fetchProject() {
  try {
    const response = await api.get(`/projects/${projectId.value}`)
    project.value = response.data
  } catch (error) {
    console.error('Failed to fetch project:', error)
    router.push('/projects')
  }
}

async function fetchProgression() {
  try {
    const response = await api.get(`/projects/${projectId.value}/progression`)
    progression.value = response.data
  } catch (error) {
    console.error('Failed to fetch progression:', error)
  }
}

async function fetchEvents() {
  try {
    const response = await api.get(`/projects/${projectId.value}/events`)
    events.value = response.data
    playbackStore.setEvents(events.value)
  } catch (error) {
    console.error('Failed to fetch events:', error)
  } finally {
    loading.value = false
  }
}

function handleSelectEvent(eventId: string | null) {
  selectedEventId.value = eventId
}

async function handleUpdateEvent(event: any) {
  try {
    // Update via bulk PUT
    const updatedEvents = events.value.map(e => 
      e.id === event.id ? { ...e, ...event } : e
    )
    // Transform nested chord structure to flat structure expected by backend
    const flattenedEvents = updatedEvents.map(e => ({
      root: e.chord?.root || e.root,
      quality: e.chord?.quality || e.quality,
      extensions: e.chord?.extensions || e.extensions,
      bass_note: e.chord?.bass_note || e.bass_note,
      start_bar: e.start_bar,
      start_beat: e.start_beat,
      start_tick: e.start_tick,
      duration_bars: e.duration_bars,
      duration_beats: e.duration_beats,
      duration_ticks: e.duration_ticks,
      notes: e.voicing?.notes || e.notes
    }))
    const response = await api.put(`/projects/${projectId.value}/events`, flattenedEvents)
    events.value = response.data
    playbackStore.setEvents(events.value)
  } catch (error) {
    console.error('Failed to update event:', error)
  }
}

async function handleAddEvent(event: any) {
  try {
    // Ensure quality is normalized to lowercase
    const normalizedEvent = {
      ...event,
      quality: event.quality?.toLowerCase() || 'maj'
    }
    const updatedEvents = [...events.value, normalizedEvent]
    // Transform to flat structure expected by backend
    const flattenedEvents = updatedEvents.map(e => ({
      root: e.chord?.root || e.root,
      quality: (e.chord?.quality || e.quality)?.toLowerCase() || 'maj',
      extensions: e.chord?.extensions || e.extensions,
      bass_note: e.chord?.bass_note || e.bass_note,
      start_bar: e.start_bar,
      start_beat: e.start_beat,
      start_tick: e.start_tick,
      duration_bars: e.duration_bars,
      duration_beats: e.duration_beats,
      duration_ticks: e.duration_ticks,
      notes: e.voicing?.notes || e.notes
    }))
    const response = await api.put(`/projects/${projectId.value}/events`, flattenedEvents)
    events.value = response.data
    playbackStore.setEvents(events.value)
  } catch (error) {
    console.error('Failed to add event:', error)
  }
}

async function handleReorderEvents(reorderedEvents: any[]) {
  try {
    // Transform nested chord structure to flat structure expected by backend
    const flattenedEvents = reorderedEvents.map(e => ({
      root: e.chord?.root || e.root,
      quality: e.chord?.quality || e.quality,
      extensions: e.chord?.extensions || e.extensions,
      bass_note: e.chord?.bass_note || e.bass_note,
      start_bar: e.start_bar,
      start_beat: e.start_beat,
      start_tick: e.start_tick,
      duration_bars: e.duration_bars,
      duration_beats: e.duration_beats,
      duration_ticks: e.duration_ticks,
      notes: e.voicing?.notes || e.notes
    }))
    const response = await api.put(`/projects/${projectId.value}/events`, flattenedEvents)
    events.value = response.data
    playbackStore.setEvents(events.value)
  } catch (error) {
    console.error('Failed to reorder events:', error)
  }
}

async function handleProgressionUpdate() {
  await fetchProgression()
}

async function handleApplySuggestion(chord: any) {
  // Find the last event to determine position
  const lastEvent = events.value.length > 0 
    ? events.value[events.value.length - 1]
    : null
  
  // Normalize quality to lowercase to match enum values
  const normalizedQuality = chord.quality?.toLowerCase() || 'maj'
  
  const newEvent = {
    root: chord.root,
    quality: normalizedQuality,
    extensions: chord.extensions,
    bass_note: chord.bass_note,
    start_bar: lastEvent ? lastEvent.start_bar + lastEvent.duration_bars : 0,
    start_beat: 0,
    start_tick: 0,
    duration_bars: 1,
    duration_beats: 0,
    duration_ticks: 0,
    notes: null
  }
  
  await handleAddEvent(newEvent)
}

function handleSeedChange(seed: number | null) {
  suggestionSeed.value = seed
}

function handlePlay() {
  playbackStore.play()
  isPlaying.value = true
}

function handleStop() {
  playbackStore.stop()
  isPlaying.value = false
}

function handleTempoChange(newTempo: number) {
  tempo.value = newTempo
  playbackStore.setTempo(newTempo)
}

onMounted(async () => {
  await fetchProject()
  await fetchProgression()
  await fetchEvents()
})
</script>

<style scoped>
.editor-container {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: #f5f5f5;
}

.header {
  background: white;
  padding: 1rem 2rem;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.back-btn {
  padding: 0.5rem 1rem;
  background: #e0e0e0;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

.back-btn:hover {
  background: #d0d0d0;
}

.header h1 {
  margin: 0;
  color: #333;
}

.export-btn {
  padding: 0.5rem 1rem;
  background: #667eea;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

.export-btn:hover {
  background: #5568d3;
}

.loading {
  padding: 3rem;
  text-align: center;
  color: #666;
}

.editor-content {
  display: flex;
  flex: 1;
  overflow: hidden;
}

.main-panel {
  flex: 1;
  display: flex;
  flex-direction: column;
  padding: 1rem;
}

.side-panel {
  width: 350px;
  background: white;
  border-left: 1px solid #e0e0e0;
  display: flex;
  flex-direction: column;
  overflow-y: auto;
}
</style>

