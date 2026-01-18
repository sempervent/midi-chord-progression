# API Reference

The API is available at `/api` and uses JWT authentication (except for auth endpoints).

## Authentication

### Register
```
POST /api/auth/register
Body: { email, username, password }
Returns: { access_token, refresh_token }
```

### Login
```
POST /api/auth/login
Body: { email, password }
Returns: { access_token, refresh_token }
```

### Refresh Token
```
POST /api/auth/refresh
Body: { refresh_token }
Returns: { access_token, refresh_token }
```

### Logout
```
POST /api/auth/logout
Headers: Authorization: Bearer <token>
Body: { refresh_token }
```

### Get Current User
```
GET /api/auth/me
Headers: Authorization: Bearer <token>
Returns: { id, email, username, is_active }
```

## Projects

### List Projects
```
GET /api/projects
Headers: Authorization: Bearer <token>
Returns: [ { id, name, description, created_at, updated_at } ]
```

### Create Project
```
POST /api/projects
Headers: Authorization: Bearer <token>
Body: { name, description? }
Returns: { id, name, description, created_at, updated_at }
```

### Get Project
```
GET /api/projects/{id}
Headers: Authorization: Bearer <token>
Returns: { id, name, description, created_at, updated_at }
```

### Update Project
```
PATCH /api/projects/{id}
Headers: Authorization: Bearer <token>
Body: { name, description? }
Returns: { id, name, description, created_at, updated_at }
```

### Delete Project
```
DELETE /api/projects/{id}
Headers: Authorization: Bearer <token>
Returns: 204 No Content
```

## Chord Events

### Get Events
```
GET /api/projects/{id}/events
Headers: Authorization: Bearer <token>
Returns: [ { id, chord_id, start_bar, start_beat, start_tick, duration_bars, duration_beats, duration_ticks, chord, voicing? } ]
```

### Update Events (Bulk)
```
PUT /api/projects/{id}/events
Headers: Authorization: Bearer <token>
Body: [ { root, quality, extensions?, bass_note?, start_bar, start_beat, start_tick, duration_bars, duration_beats, duration_ticks, notes? } ]
Returns: [ { id, chord_id, ... } ]
```

## Suggestions

### Get Suggestions
```
POST /api/projects/{id}/suggestions/next
Headers: Authorization: Bearer <token>
Body: { current_event_id?, seed?, constraints? }
Returns: [ { chord: { root, quality, extensions, bass_note }, explanation, score } ]
```

## Exports

### Export MIDI
```
GET /api/projects/{id}/export/midi
Headers: Authorization: Bearer <token>
Returns: MIDI file (audio/midi)
```

### Export Sheet PDF
```
GET /api/projects/{id}/export/sheet.pdf
Headers: Authorization: Bearer <token>
Returns: PDF file (application/pdf)
```

### Export Tab PDF
```
GET /api/projects/{id}/export/tab.pdf
Headers: Authorization: Bearer <token>
Returns: PDF file (application/pdf)
```

## WebSocket

### Connect
```
WS /api/ws/projects/{id}
```

Send messages:
- `{ "type": "ping" }` - Keepalive
- `{ "type": "broadcast", ... }` - Broadcast to other clients

Receive messages:
- `{ "type": "pong" }` - Response to ping
- `{ "type": "project_updated" }` - Project was modified

