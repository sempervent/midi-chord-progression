# MIDI Chord Progression

A full-stack application for creating, editing, rendering, and exporting chord progressions with deterministic theory-driven suggestions.

## Features

- **User Authentication**: Secure JWT-based authentication with refresh tokens
- **Project Management**: Create and manage multiple chord progression projects
- **Interactive Editor**: Timeline-based editor with chord event management
- **Playback**: Real-time playback using Tone.js
- **Deterministic Suggestions**: Theory-driven chord suggestions with seed control
- **Exports**: 
  - MIDI file export
  - Sheet music PDF
  - ASCII tab PDF
- **WebSocket Support**: Real-time collaboration updates

## Tech Stack

### Backend
- FastAPI (Python 3.12+)
- SQLAlchemy 2.x + Alembic
- PostgreSQL
- JWT authentication

### Frontend
- Vue 3 + TypeScript
- Vite
- Tone.js
- Pinia
- PDF.js

## Getting Started

See the [Quickstart Guide](quickstart.md) for local development setup.

## Documentation

- [Architecture Overview](architecture.md)
- [API Reference](api.md)
- [Theory Engine](theory.md)
- [Export Pipeline](exports.md)

