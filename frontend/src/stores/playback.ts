import { defineStore } from 'pinia'
import * as Tone from 'tone'

interface ChordEvent {
  id: string
  start_bar: number
  start_beat: number
  start_tick: number
  duration_bars: number
  duration_beats: number
  duration_ticks: number
  chord: {
    root: string
    quality: string
    extensions?: string
  }
  voicing?: {
    notes: string[]
  }
}

export const usePlaybackStore = defineStore('playback', () => {
  let events: ChordEvent[] = []
  let tempo = 120
  let isPlaying = false
  let scheduledEvents: number[] = []

  function setEvents(newEvents: ChordEvent[]) {
    events = newEvents
  }

  function setTempo(newTempo: number) {
    tempo = newTempo
    Tone.Transport.bpm.value = newTempo
  }

  function noteNameToMidi(noteName: string): number {
    const noteMap: Record<string, number> = {
      'C': 0, 'C#': 1, 'Db': 1, 'D': 2, 'D#': 3, 'Eb': 3,
      'E': 4, 'F': 5, 'F#': 6, 'Gb': 6, 'G': 7, 'G#': 8,
      'Ab': 8, 'A': 9, 'A#': 10, 'Bb': 10, 'B': 11
    }

    const note = noteName.replace(/[0-9]/g, '')
    const octave = parseInt(noteName.replace(/[^0-9]/g, '')) || 4

    let noteKey = note
    if (note.length === 2 && note[1] === 'b') {
      noteKey = note
    } else if (note.length === 2 && note[1] === '#') {
      noteKey = note[0] + '#'
    } else {
      noteKey = note[0]
    }

    const noteValue = noteMap[noteKey] || 0
    return noteValue + (octave + 1) * 12
  }

  function getVoicingNotes(event: ChordEvent): string[] {
    if (event.voicing && event.voicing.notes) {
      return event.voicing.notes
    }
    // Generate default voicing
    const root = event.chord.root
    const quality = event.chord.quality
    const rootMidi = noteNameToMidi(root + '4')
    
    let third: number
    if (quality === 'min') {
      third = rootMidi + 3
    } else {
      third = rootMidi + 4
    }
    const fifth = rootMidi + 7

    // Convert back to note names (simplified)
    return [
      root + '4',
      Tone.Frequency(third, 'midi').toNote(),
      Tone.Frequency(fifth, 'midi').toNote()
    ]
  }

  function play() {
    if (isPlaying) return

    Tone.start()
    Tone.Transport.bpm.value = tempo
    Tone.Transport.start()

    const synth = new Tone.PolySynth(Tone.Synth).toDestination()

    scheduledEvents = []

    events.forEach((event) => {
      // Calculate start time in seconds
      const beatsPerBar = 4 // Simplified
      const startTime = (
        event.start_bar * beatsPerBar * (60 / tempo) +
        event.start_beat * (60 / tempo) +
        event.start_tick * (60 / tempo) / 480
      )

      const duration = (
        event.duration_bars * beatsPerBar * (60 / tempo) +
        event.duration_beats * (60 / tempo) +
        event.duration_ticks * (60 / tempo) / 480
      )

      const notes = getVoicingNotes(event)
      const midiNotes = notes.map(n => noteNameToMidi(n))

      const id = Tone.Transport.schedule(() => {
        synth.triggerAttackRelease(midiNotes, duration)
      }, startTime)

      scheduledEvents.push(id)
    })

    isPlaying = true
  }

  function stop() {
    Tone.Transport.stop()
    Tone.Transport.cancel()
    scheduledEvents = []
    isPlaying = false
  }

  return {
    setEvents,
    setTempo,
    play,
    stop
  }
})

