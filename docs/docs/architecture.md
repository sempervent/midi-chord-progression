# Architecture Overview

## System Architecture

The application follows a traditional client-server architecture with a PostgreSQL database as the single source of truth.

```
┌─────────────┐
│   Frontend  │ (Vue 3 + TypeScript)
│  (Port 5173)│
└──────┬──────┘
       │ HTTP/WebSocket
       │
┌──────▼──────┐
│   Backend   │ (FastAPI)
│ (Port 8000) │
└──────┬──────┘
       │
┌──────▼──────┐
│  PostgreSQL │ (Port 5432)
└─────────────┘
```

## Database Schema

The database uses a normalized relational schema:

- **users**: User accounts
- **refresh_tokens**: JWT refresh token storage
- **projects**: User projects
- **progressions**: Chord progressions within projects
- **chord_events**: Individual chord events in time
- **chords**: Chord definitions (root, quality, extensions)
- **voicings**: Explicit note voicings for chord events
- **tempo_events**: Tempo automation
- **sections**: Time signature and key changes

All relationships use foreign keys with CASCADE deletes to maintain referential integrity.

## Backend Structure

```
backend/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── endpoints/
│   │       │   ├── auth.py
│   │       │   ├── projects.py
│   │       │   ├── suggestions.py
│   │       │   ├── exports.py
│   │       │   └── websocket.py
│   │       └── api.py
│   ├── core/
│   │   ├── config.py
│   │   ├── security.py
│   │   └── dependencies.py
│   ├── db/
│   │   ├── database.py
│   │   └── models.py
│   ├── services/
│   │   ├── midi_export.py
│   │   └── pdf_export.py
│   └── main.py
├── alembic/
│   └── versions/
└── tests/
```

## Frontend Structure

```
frontend/
├── src/
│   ├── components/
│   │   ├── TransportControls.vue
│   │   ├── TimelineEditor.vue
│   │   ├── SuggestionPanel.vue
│   │   ├── ChordEditor.vue
│   │   └── ExportModal.vue
│   ├── views/
│   │   ├── LoginView.vue
│   │   ├── RegisterView.vue
│   │   ├── ProjectsView.vue
│   │   └── ProjectEditorView.vue
│   ├── stores/
│   │   ├── auth.ts
│   │   └── playback.ts
│   ├── services/
│   │   └── api.ts
│   └── router/
│       └── index.ts
```

## Authentication Flow

1. User registers/logs in
2. Backend returns access token (30 min) and refresh token (7 days)
3. Frontend stores tokens in localStorage
4. API requests include access token in Authorization header
5. On 401, frontend automatically refreshes using refresh token
6. Refresh token rotation on each refresh

## Data Flow

1. User creates/edits chord events in frontend
2. Frontend sends bulk update to `/api/projects/{id}/events`
3. Backend validates ownership and updates database
4. WebSocket broadcasts update to other connected clients
5. Frontend updates local state

## Suggestion Engine

The suggestion engine is deterministic:

1. Takes current chord, progression context, and seed
2. Generates candidate chords based on circle of fifths and functional harmony
3. Scores each candidate
4. Applies deterministic random factor (using seed)
5. Returns top N suggestions

Same inputs + same seed = identical suggestions.

