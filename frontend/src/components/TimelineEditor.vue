<template>
  <div class="timeline-editor">
    <div class="timeline-grid">
      <div
        v-for="(bar, barIndex) in bars"
        :key="barIndex"
        class="bar"
      >
        <div class="bar-label">{{ barIndex + 1 }}</div>
        <div class="bar-content" @drop="handleDrop($event, barIndex)" @dragover.prevent>
          <div
            v-for="event in getEventsForBar(barIndex)"
            :key="event.id"
            class="chord-cell"
            :class="{ selected: event.id === selectedEventId, dragging: draggedEventId === event.id }"
            :draggable="true"
            @click="$emit('select-event', event.id)"
            @dragstart="handleDragStart($event, event)"
            @dragend="handleDragEnd"
          >
            <div class="chord-symbol">
              {{ getChordSymbol(event) }}
            </div>
          </div>
          <div v-if="getEventsForBar(barIndex).length === 0" class="drop-zone">
            Drop chord here
          </div>
        </div>
      </div>
      <button @click="handleAddBar" class="add-bar-btn">+ Add Bar</button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'

const props = defineProps<{
  events: any[]
  selectedEventId: string | null
}>()

const emit = defineEmits<{
  'select-event': [eventId: string | null]
  'update-event': [event: any]
  'add-event': [event: any]
  'reorder-events': [events: any[]]
}>()

const draggedEventId = ref<string | null>(null)
const draggedEvent = ref<any | null>(null)

const maxBar = computed(() => {
  if (props.events.length === 0) return 3
  return Math.max(...props.events.map(e => e.start_bar + e.duration_bars), 3)
})

const bars = computed(() => {
  return Array.from({ length: maxBar.value }, (_, i) => i)
})

function getEventsForBar(barIndex: number) {
  return props.events.filter(e => e.start_bar === barIndex)
}

function getChordSymbol(event: any) {
  let symbol = event.chord.root
  if (event.chord.quality === 'min') {
    symbol += 'm'
  } else if (event.chord.quality === 'dim') {
    symbol += '°'
  } else if (event.chord.quality === 'aug') {
    symbol += '+'
  }
  if (event.chord.extensions) {
    symbol += event.chord.extensions
  }
  if (event.chord.bass_note) {
    symbol += `/${event.chord.bass_note}`
  }
  return symbol
}

function handleAddBar() {
  // Emit event to add a new bar (empty for now)
  emit('add-event', {
    root: 'C',
    quality: 'maj', // lowercase to match enum
    start_bar: maxBar.value,
    start_beat: 0,
    start_tick: 0,
    duration_bars: 1,
    duration_beats: 0,
    duration_ticks: 0
  })
}

function handleDragStart(event: DragEvent, chordEvent: any) {
  draggedEventId.value = chordEvent.id
  draggedEvent.value = chordEvent
  if (event.dataTransfer) {
    event.dataTransfer.effectAllowed = 'move'
    event.dataTransfer.setData('text/plain', chordEvent.id)
  }
}

function handleDragEnd() {
  draggedEventId.value = null
  draggedEvent.value = null
}

function handleDrop(event: DragEvent, targetBar: number) {
  event.preventDefault()
  if (!draggedEvent.value) return

  // Update the event's start_bar
  const updatedEvents = props.events.map(e => {
    if (e.id === draggedEvent.value.id) {
      return {
        ...e,
        start_bar: targetBar,
        start_beat: 0,
        start_tick: 0
      }
    }
    return e
  })

  // Sort by position
  updatedEvents.sort((a, b) => {
    if (a.start_bar !== b.start_bar) return a.start_bar - b.start_bar
    if (a.start_beat !== b.start_beat) return a.start_beat - b.start_beat
    return a.start_tick - b.start_tick
  })

  emit('reorder-events', updatedEvents)
  draggedEventId.value = null
  draggedEvent.value = null
}
</script>

<style scoped>
.timeline-editor {
  flex: 1;
  overflow-y: auto;
  background: white;
  border-radius: 8px;
  padding: 1rem;
}

.timeline-grid {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.bar {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 0.5rem;
  border: 1px solid #e0e0e0;
  border-radius: 4px;
}

.bar-label {
  width: 40px;
  font-weight: 600;
  color: #666;
}

.bar-content {
  display: flex;
  gap: 0.5rem;
  flex: 1;
}

.chord-cell {
  min-width: 100px;
  padding: 1rem;
  background: #f0f0f0;
  border: 2px solid transparent;
  border-radius: 4px;
  cursor: move;
  transition: all 0.2s;
  user-select: none;
}

.chord-cell.dragging {
  opacity: 0.5;
  cursor: grabbing;
}

.chord-cell:hover {
  background: #e0e0e0;
}

.chord-cell.selected {
  border-color: #667eea;
  background: #e8eaf6;
}

.chord-symbol {
  font-size: 1.2rem;
  font-weight: 600;
  color: #333;
  text-align: center;
}

.add-bar-btn {
  padding: 0.75rem;
  background: #f0f0f0;
  border: 2px dashed #ccc;
  border-radius: 4px;
  cursor: pointer;
  color: #666;
}

.add-bar-btn:hover {
  background: #e0e0e0;
  border-color: #999;
}

.drop-zone {
  min-height: 60px;
  border: 2px dashed #ccc;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #999;
  font-size: 0.875rem;
  flex: 1;
}

.bar-content {
  min-height: 60px;
}
</style>

