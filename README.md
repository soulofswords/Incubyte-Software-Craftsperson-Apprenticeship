# Event Ticket Booking System

A React and Tailwind single-page app backed by a FastAPI REST API and a persistent SQLite database. SQLAlchemy handles persistence. The API uses JWTs for authentication and checks user roles before running admin actions.

- Customers can register, sign in, filter upcoming events, choose a ticket quantity, and manage their own bookings.
- Confirmed bookings store the price at purchase. Cancelling before the event starts returns the tickets to inventory. Concurrent requests cannot cancel the same booking twice.
- Admins can create, edit, and delete events and add seats. The admin list includes past events. Deleting an event also deletes its bookings, as indicated in the confirmation dialog.

## Run locally on Windows

The verification run used Python 3.11 and Node.js 24. Use two PowerShell windows from the repository root.

### Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:ADMIN_EMAIL = 'admin@example.com'
$env:ADMIN_PASSWORD = 'pick-a-local-password'
$env:JWT_SECRET = python -c "import secrets; print(secrets.token_urlsafe(32))"
.\.venv\Scripts\python.exe -m uvicorn app.main:create_app --factory --reload
```

The API listens on port `8000`, with interactive documentation at [FastAPI Swagger UI](http://127.0.0.1:8000/docs). The app creates `backend/data/tickets.db` on first run. To use a different database, set `DATABASE_URL` before starting the API. The two admin variables seed the account on first startup. Set a consistent `JWT_SECRET` to keep sessions valid across restarts. Without one, each API process creates a fresh key.

### Frontend

```powershell
cd frontend
npm.cmd ci
npm.cmd run dev
```

Open [Event Tickets](http://localhost:5173). Sign in with the seeded admin account to create an upcoming event and set its price and seats. Log out and register a separate customer account to test search, booking, and cancellation. Event times display in the browser's timezone. The date filters use UTC calendar days.

Vite proxies `/api` to port `8000`. If using another API port, set `API_PROXY_TARGET` in the frontend terminal before starting Vite. Run `npm.cmd run build` to generate `frontend/dist`. A deployed frontend needs a same-origin `/api` route to the backend.

## Tests

From `backend` after installing requirements:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

See the [test report](docs/test-report.md) for backend coverage, clean install and build results, and the Chrome scenarios. The verification branch records failing regression tests and fixes in separate commits.

## Screenshots

### Event search and availability

![Upcoming events, search filters, and a sold-out event](docs/screenshots/events.png)

### Booking history

![Confirmed booking with price, quantity, and cancellation control](docs/screenshots/bookings.png)

### Admin event management

![Admin form, event list, and seat management](docs/screenshots/admin.png)

[View the 390 px mobile layout](docs/screenshots/events-mobile.png).

## My AI Usage

- **DeepAI Code** helped plan and scaffold the original FastAPI and React app and draft the initial tests. The original notes record an enum-storage correction, a missing test import, and a stale API process on port `8000`.
- **OpenAI Codex** checked the existing implementation against the assessment, ran the baseline suite, wrote failing regression tests, repaired the affected flows, and tested the browser against a separate SQLite database. It also consolidated duplicate React forms and captured the screenshots.
- **Workflow reflection**. AI accelerated the initial implementation and subsequent debugging. The original suite passed, but it missed clean-start behavior and a concurrent cancellation case. Running the app in a clean environment, reproducing those failures before fixing them, and exercising the React flows in Chrome established which behavior actually worked.
- **Chat history**. [`prompts/`](prompts/README.md) contains screenshots of earlier Codex requests. The assessment also calls for the original, complete session exports.
