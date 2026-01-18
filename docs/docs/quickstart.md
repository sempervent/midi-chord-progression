# Quickstart Guide

## Prerequisites

- Docker and Docker Compose
- Make (optional, for convenience commands)

## Local Development

1. Clone the repository:
```bash
git clone git@github.com:sempervent/midi-chord-progression.git
cd midi-chord-progression
```

2. Start all services:
```bash
docker compose up --build
```

This will start:
- PostgreSQL database (port 5432)
- Backend API (port 8000)
- Frontend dev server (port 5173)
- Migration service (runs automatically)

3. Access the application:
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## First Steps

1. Register a new account at http://localhost:5173/register
2. Create a new project
3. Add chords to the timeline
4. Use the suggestion panel to get theory-driven chord suggestions
5. Export your progression as MIDI or PDF

## Development Commands

```bash
# Start services
make dev

# Run tests
make test

# Lint code
make lint

# Fix linting issues
make lint-fix

# Build documentation
make docs

# Clean up
make clean
```

## Environment Variables

Backend environment variables (set in docker-compose.yaml or .env):
- `DATABASE_URL`: PostgreSQL connection string
- `SECRET_KEY`: JWT secret key
- `ACCESS_TOKEN_EXPIRE_MINUTES`: Access token expiration (default: 30)
- `REFRESH_TOKEN_EXPIRE_DAYS`: Refresh token expiration (default: 7)

Frontend environment variables:
- `VITE_API_URL`: Backend API URL (default: http://localhost:8000)

