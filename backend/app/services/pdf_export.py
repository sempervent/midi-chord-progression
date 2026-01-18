from sqlalchemy.orm import Session
from app.db.models import Progression, ChordEvent, Chord, Voicing
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
import io


def generate_sheet_pdf(progression: Progression, db: Session) -> bytes:
    """Generate sheet music PDF with chord symbols."""
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    # Title
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, height - 50, progression.name or "Chord Progression")

    # Get chord events
    chord_events = db.query(ChordEvent).filter(
        ChordEvent.progression_id == progression.id
    ).order_by(ChordEvent.start_bar, ChordEvent.start_beat).all()

    y_position = height - 100
    x_position = 50
    bar_width = 100
    max_width = width - 100

    current_bar = 0
    for event in chord_events:
        # New line if needed
        if event.start_bar != current_bar and x_position > max_width - bar_width:
            y_position -= 40
            x_position = 50
            if y_position < 100:
                c.showPage()
                y_position = height - 50

        # Draw chord symbol
        chord_symbol = event.chord.root
        if event.chord.quality == "min":
            chord_symbol += "m"
        elif event.chord.quality == "dim":
            chord_symbol += "°"
        elif event.chord.quality == "aug":
            chord_symbol += "+"
        elif event.chord.quality == "sus2":
            chord_symbol += "sus2"
        elif event.chord.quality == "sus4":
            chord_symbol += "sus4"

        if event.chord.extensions:
            chord_symbol += event.chord.extensions

        if event.chord.bass_note:
            chord_symbol += f"/{event.chord.bass_note}"

        c.setFont("Helvetica", 12)
        c.drawString(x_position, y_position, chord_symbol)

        # Draw bar line
        if event.start_bar != current_bar:
            c.line(x_position - 5, y_position - 10, x_position - 5, y_position + 10)
            current_bar = event.start_bar

        x_position += bar_width

    # Final bar line
    c.line(x_position, y_position - 10, x_position, y_position + 10)

    c.save()
    return buffer.getvalue()


def note_name_to_fret(note_name: str, string_tuning: str) -> int:
    """Convert note name to fret number on a given string."""
    note_map = {
        "C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3,
        "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8,
        "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11
    }

    # Parse note
    note = note_name.rstrip("0123456789")
    octave = int(note_name[len(note):]) if note_name[len(note):] else 4

    # Handle sharps/flats
    if len(note) == 2:
        if note[1] == "#":
            note_key = note[0] + "#"
        elif note[1] == "b":
            note_key = note
        else:
            note_key = note[0]
    else:
        note_key = note

    note_value = note_map.get(note_key, 0) + (octave * 12)

    # Parse string tuning
    string_note = string_tuning.rstrip("0123456789")
    string_octave = int(string_tuning[len(string_note):]) if string_tuning[len(string_note):] else 4

    if len(string_note) == 2:
        if string_note[1] == "#":
            string_key = string_note[0] + "#"
        elif string_note[1] == "b":
            string_key = string_note
        else:
            string_key = string_note[0]
    else:
        string_key = string_note

    string_value = note_map.get(string_key, 0) + (string_octave * 12)

    fret = note_value - string_value
    if fret < 0:
        fret += 12  # Wrap around
    return fret


def generate_tab_pdf(progression: Progression, db: Session) -> bytes:
    """Generate ASCII tab PDF."""
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    # Standard guitar tuning
    strings = ["E2", "A2", "D3", "G3", "B3", "E4"]

    # Title
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, height - 50, f"{progression.name or 'Chord Progression'} - Tab")

    # Get chord events
    chord_events = db.query(ChordEvent).filter(
        ChordEvent.progression_id == progression.id
    ).order_by(ChordEvent.start_bar, ChordEvent.start_beat).all()

    y_position = height - 100
    x_start = 50
    string_spacing = 15
    chord_width = 80

    for event in chord_events:
        # Get voicing notes
        notes = []
        if event.voicing and event.voicing.notes:
            notes = event.voicing.notes
        else:
            # Generate default voicing
            root_midi = note_name_to_fret(event.chord.root + "4", "E4")
            # Simplified: just use root
            notes = [event.chord.root + "4"]

        # Draw tab for this chord
        x_position = x_start

        # Draw string labels
        c.setFont("Helvetica", 10)
        for i, string_tuning in enumerate(strings):
            y = y_position - (i * string_spacing)
            c.drawString(x_position, y, string_tuning[0])  # Just the note name

        x_position += 20

        # Draw frets
        fret_positions = {}
        for note_name in notes:
            # Try to find best string for each note
            for string_tuning in strings:
                fret = note_name_to_fret(note_name, string_tuning)
                if 0 <= fret <= 12:  # Reasonable fret range
                    if string_tuning not in fret_positions or fret < fret_positions[string_tuning]:
                        fret_positions[string_tuning] = fret
                    break

        # Draw tab numbers
        for i, string_tuning in enumerate(strings):
            y = y_position - (i * string_spacing)
            if string_tuning in fret_positions:
                c.drawString(x_position, y, str(fret_positions[string_tuning]))
            else:
                c.drawString(x_position, y, "-")

        # Draw chord symbol above
        chord_symbol = event.chord.root
        if event.chord.quality == "min":
            chord_symbol += "m"
        if event.chord.extensions:
            chord_symbol += event.chord.extensions

        c.setFont("Helvetica", 10)
        c.drawString(x_start, y_position + 20, chord_symbol)

        x_start += chord_width

        # New line if needed
        if x_start > width - 100:
            y_position -= 120
            x_start = 50
            if y_position < 100:
                c.showPage()
                y_position = height - 50
                x_start = 50

    c.save()
    return buffer.getvalue()

