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

## Quick Start

```bash
# Start all services
docker compose up --build

# Access the application
# Frontend: http://localhost:5173
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

## Development

```bash
# Run tests
make test

# Lint code
make lint

# Build documentation
make docs
```

## Documentation

See [docs/](docs/) for detailed documentation:
- [Quickstart Guide](docs/docs/quickstart.md)
- [Architecture](docs/docs/architecture.md)
- [API Reference](docs/docs/api.md)
- [Theory Engine](docs/docs/theory.md)
- [Export Pipeline](docs/docs/exports.md)

## Tech Stack

- **Backend**: FastAPI, SQLAlchemy, PostgreSQL, Alembic
- **Frontend**: Vue 3, TypeScript, Tone.js, Pinia
- **Infrastructure**: Docker Compose
- **Testing**: pytest, Vitest
- **Linting**: ruff, Biome
