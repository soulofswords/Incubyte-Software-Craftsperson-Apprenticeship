# Test report

Verified on 11 December 2026 on Windows with Python 3.11.9, Node.js 24.19.0, npm 11.17.0, and Google Chrome 159.

| Check | Result |
| --- | --- |
| Original backend suite | 53 passed |
| Added regression tests | Six observed failures before their fixes |
| Final backend suite in a clean virtual environment | 59 passed in 33.00 seconds |
| Backend statement coverage across `app/` | 98%, with 428 of 436 statements covered |
| Clean frontend install and production build | `npm ci` and `npm run build` passed |
| Chrome against the built frontend and an isolated SQLite database | All scenarios below passed |

The final Python suite emitted two dependency deprecation warnings, one from FastAPI's OpenTelemetry integration and one from the Starlette test client.

## Backend regressions

- A clean checkout creates the default SQLite database on startup.
- An unconfigured process generates its own JWT signing key.
- Booking history returns the event and its current start time while preserving the original booking total after a price change.
- Concurrent cancellation requests yield one success and one conflict, with correct inventory afterward.
- Event updates reject explicitly null fields before changing data.
- The management list includes past events and rejects regular users.

To reproduce statement coverage, run these from `backend` after installing the requirements:

```powershell
.\.venv\Scripts\python.exe -m pip install coverage==7.18.0
.\.venv\Scripts\python.exe -m coverage run --source=app -m pytest -q
.\.venv\Scripts\python.exe -m coverage report -m
```

## Browser scenarios

Playwright drove Chrome against the Vite production preview and a separate FastAPI process. It used desktop and 390 px mobile viewports and the `Asia/Kolkata` timezone.

- Signed in as an admin, created events, deleted a past event, verified that the edit form preserved local time, changed a venue, and added seats.
- Registered a customer, confirmed admin navigation was unavailable, combined all search filters, reset them, and checked that a sold-out event could not be booked.
- Checked that a quantity of zero disabled confirmation, booked two tickets at the displayed total, checked that seat availability fell, then cancelled the booking and confirmed seats were restored.
- Verified the mobile catalogue had no horizontal overflow. Advanced the browser clock past an event's start and checked that its booking button disabled and the cancellation button disappeared. The run recorded no uncaught page errors or 5xx responses.

The [screenshots](screenshots/) show the same app with demonstration data.

## Frontend refactor verification

The production build and all browser scenarios above passed again against a fresh SQLite database after the form cleanup. An additional Chrome run verified switching between registration and login, retrying after a wrong password, rejecting zero added seats, and adding seats with Enter.
