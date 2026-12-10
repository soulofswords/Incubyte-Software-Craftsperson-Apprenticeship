# Event Ticket Booking System

FastAPI + SQLAlchemy (SQLite) backend with JWT auth, and a React 19 + Vite + Tailwind frontend.

## Features

- Register / log in (JWT). Admin account is seeded from env vars.
- Admins create, update and delete events. Past events are hidden.
- Users search events (name, venue, category, date range, price range) and book tickets.
- Bookings are protected against overselling with a conditional seat update.
- Users see and cancel their own bookings (owner only, before the event starts, once only; seats are restored).

## Setup

### Backend

```bash
cd backend
python -m venv .venv && source .venv/Scripts/activate   # Windows Git Bash
pip install -r requirements.txt

export ADMIN_EMAIL=admin@example.com
export ADMIN_PASSWORD=adminpass123
export JWT_SECRET=change-me
# optional: DATABASE_URL (default sqlite:///data/tickets.db)

uvicorn app.main:create_app --factory --reload
```

API runs on http://127.0.0.1:8000.

### Frontend

```bash
cd frontend
npm install
npm run dev        # http://localhost:5173, proxies /api to the backend
npm run build      # production build
```

## Running tests

```bash
cd backend
python -m pytest -q
```

Latest run: **53 passed**.

## Commit history and TDD

Features were built test-first: a red commit with failing tests, then a green commit with the implementation. Every commit carries an AI co-author trailer.

## Screenshots

Screenshots are not included yet. The UI was checked in a browser; the events page renders with search, event cards and booking buttons.

## My AI Usage

- Tool: DeepAI Code agent, used for planning, writing tests and code, and checking the UI in a browser preview.
- Verification: test suite and frontend build were run locally before each commit.
- Corrections made to AI output: an enum-storage bug, a missing test import, and a stale process holding port 8000.
- Prompt history: to be exported into `prompts/`.
