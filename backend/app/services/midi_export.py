from sqlalchemy.orm import Session
from app.db.models import Progression, ChordEvent, Chord, Voicing, TempoEvent
import mido
from mido import MidiFile, MidiTrack, Message
import io


def note_name_to_midi_number(note_name: str) -> int:
    """Convert note name (e.g., 'C4', 'A#3') to MIDI number."""
    note_map = {
        "C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3,
        "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8,
        "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11
    }

    if not note_name:
        raise ValueError("Empty note name")

    # Parse note name - extract note and octave
    import re
    match = re.match(r'^([A-G][#b]?)(\d+)?$', note_name)
    if not match:
        raise ValueError(f"Invalid note name format: {note_name}")
    
    note = match.group(1)
    octave_str = match.group(2)
    octave = int(octave_str) if octave_str else 4

    # Get MIDI note value
    note_value = note_map.get(note, 0)
    midi_number = note_value + (octave + 1) * 12
    
    if not (0 <= midi_number <= 127):
        raise ValueError(f"MIDI number out of range: {midi_number}")
    
    return midi_number


def _midi_to_note_name(midi_number: int) -> str:
    """Convert MIDI number to note name (simplified)."""
    note_names = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
    octave = (midi_number // 12) - 1
    note_index = midi_number % 12
    return note_names[note_index] + str(octave)


def ticks_to_midi_ticks(ticks: int, tempo: float, ticks_per_beat: int = 480) -> int:
    """Convert musical ticks to MIDI ticks."""
    # Assuming 4/4 time, 1 beat = ticks_per_beat MIDI ticks
    # tempo is BPM
    beats_per_second = tempo / 60.0
    seconds = ticks / (beats_per_second * ticks_per_beat)
    return int(seconds * ticks_per_beat)


def generate_midi(progression: Progression, db: Session) -> bytes:
    """Generate MIDI file from progression."""
    mid = MidiFile(ticks_per_beat=480)
    track = MidiTrack()
    mid.tracks.append(track)

    # Set tempo
    tempo = mido.bpm2tempo(progression.default_tempo)
    track.append(Message("set_tempo", tempo=tempo, time=0))

    # Get tempo events
    tempo_events = db.query(TempoEvent).filter(
        TempoEvent.progression_id == progression.id
    ).order_by(TempoEvent.start_bar, TempoEvent.start_beat).all()

    # Get chord events
    chord_events = db.query(ChordEvent).filter(
        ChordEvent.progression_id == progression.id
    ).order_by(ChordEvent.start_bar, ChordEvent.start_beat, ChordEvent.start_tick).all()

    current_time = 0
    last_tempo = progression.default_tempo

    for event in chord_events:
        # Calculate start time in MIDI ticks
        # Simplified: assume 4/4, 1 bar = 4 beats
        beats_per_bar = progression.time_signature_numerator
        event_start_ticks = (
            event.start_bar * beats_per_bar * 480 +
            event.start_beat * 480 +
            event.start_tick
        )

        # Check for tempo changes before this event
        for tempo_event in tempo_events:
            tempo_start_ticks = (
                tempo_event.start_bar * beats_per_bar * 480 +
                tempo_event.start_beat * 480
            )
            if tempo_start_ticks < event_start_ticks and tempo_event.tempo_bpm != last_tempo:
                # Update tempo
                tempo = mido.bpm2tempo(tempo_event.tempo_bpm)
                track.append(Message("set_tempo", tempo=tempo, time=event_start_ticks - current_time))
                current_time = event_start_ticks
                last_tempo = tempo_event.tempo_bpm

        # Calculate delay
        delay = event_start_ticks - current_time
        if delay < 0:
            delay = 0

        # Get voicing notes
        notes = []
        if event.voicing and event.voicing.notes:
            notes = event.voicing.notes
        else:
            # Generate default voicing from chord
            # Simplified: just use root, third, fifth
            try:
                root_midi = note_name_to_midi_number(event.chord.root + "4")
                if event.chord.quality == "min":
                    third = root_midi + 3
                else:
                    third = root_midi + 4
                fifth = root_midi + 7
                # Convert MIDI numbers back to note names
                notes = [
                    event.chord.root + "4",
                    _midi_to_note_name(third),
                    _midi_to_note_name(fifth)
                ]
            except (ValueError, KeyError):
                # Fallback: just use root
                notes = [event.chord.root + "4"]

        # Convert note names to MIDI numbers
        midi_notes = []
        for note_name in notes:
            try:
                midi_num = note_name_to_midi_number(note_name)
                if 0 <= midi_num <= 127:  # Valid MIDI range
                    midi_notes.append(midi_num)
            except (ValueError, KeyError, TypeError):
                continue

        # Note on
        for midi_note in midi_notes:
            track.append(Message("note_on", note=midi_note, velocity=64, time=delay if delay > 0 else 0))
        if delay > 0:
            delay = 0  # Only delay first note

        # Calculate duration
        duration_ticks = (
            event.duration_bars * beats_per_bar * 480 +
            event.duration_beats * 480 +
            event.duration_ticks
        )

        # Note off
        for midi_note in midi_notes:
            track.append(Message("note_off", note=midi_note, velocity=64, time=duration_ticks))

        current_time = event_start_ticks + duration_ticks

    # Save to bytes
    buffer = io.BytesIO()
    mid.save(file=buffer)
    return buffer.getvalue()

