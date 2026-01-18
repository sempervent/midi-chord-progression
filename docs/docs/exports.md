# Export Pipeline

## MIDI Export

The MIDI export generates a Standard MIDI File (SMF) using the `mido` library.

### Process

1. Query all chord events for the progression
2. Query tempo events for automation
3. Convert chord events to MIDI notes:
   - Use voicing notes if available
   - Otherwise generate default voicing (root, third, fifth)
4. Schedule note on/off events in MIDI timeline
5. Apply tempo changes
6. Generate MIDI file bytes

### Output

- Format: Standard MIDI File (.mid)
- Ticks per beat: 480
- Tempo: From progression default or tempo events

## Sheet Music PDF

Generates a PDF with chord symbols using ReportLab.

### Process

1. Query chord events
2. Layout chord symbols on staff lines (simplified)
3. Draw bar lines
4. Render to PDF

### Output

- Format: PDF
- Content: Chord symbols with bar lines
- Layout: Horizontal timeline

## ASCII Tab PDF

Generates a PDF with guitar tablature using ReportLab.

### Process

1. Query chord events with voicings
2. Map notes to guitar strings (standard tuning: EADGBE)
3. Calculate fret positions
4. Draw tablature notation
5. Render to PDF

### Output

- Format: PDF
- Content: Guitar tablature
- Tuning: Standard (EADGBE)

## Dependencies

- **mido**: MIDI file generation
- **ReportLab**: PDF generation
- **MuseScore**: Optional, for advanced sheet music rendering (not currently used)

## Future Improvements

- Use MusicXML + MuseScore for professional sheet music
- Support multiple instruments
- Add rhythm notation
- Support custom tunings

