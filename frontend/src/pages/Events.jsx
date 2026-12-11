import { useEffect, useState } from "react";
import { api } from "../api.js";
import { ErrorText, SubmitButton, formatDate, formatPrice, useEventClock, utcDate } from "../components.jsx";

const FILTER_FIELDS = [
  ["name", "Name"],
  ["venue", "Venue"],
  ["category", "Category"],
  ["date_from", "From", "date"],
  ["date_to", "To", "date"],
  ["min_price", "Min price", "number"],
  ["max_price", "Max price", "number"],
];

export default function Events() {
  const [search, setSearch] = useState("");
  const [events, setEvents] = useState([]);
  const [error, setError] = useState("");
  const [selectedEvent, setSelectedEvent] = useState(null);
  const [message, setMessage] = useState("");
  const now = useEventClock(events, "starts_at");

  async function load(query = "") {
    setError("");
    try {
      setEvents(await api(query ? `/events/search?${query}` : "/events"));
    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {
    load();
  }, []);

  function handleSearch(event) {
    event.preventDefault();
    const values = [...new FormData(event.currentTarget)].filter(([, value]) => value !== "");
    const query = new URLSearchParams(values).toString();
    setSearch(query);
    load(query);
  }

  const inputClass = "w-full rounded-lg border border-slate-300 px-3 py-2 text-sm";

  return (
    <section className="space-y-6">
      <h1 className="text-2xl font-semibold">Upcoming events</h1>

      <form onSubmit={handleSearch} onReset={() => { setSearch(""); load(); }} className="grid grid-cols-2 gap-3 rounded-xl bg-white p-4 shadow md:grid-cols-4">
        {FILTER_FIELDS.map(([key, label, type = "text"]) => (
          <label key={key} className="min-w-0 text-xs font-medium text-slate-600">
            {label}
            <input
              type={type}
              name={key}
              step={type === "number" ? "0.01" : undefined}
              min={type === "number" ? "0" : undefined}
              aria-label={label}
              className={inputClass}
            />
          </label>
        ))}
        <div className="flex items-end gap-2">
          <SubmitButton>Search</SubmitButton>
          <button type="reset" className="rounded-lg px-3 py-2 text-sm text-slate-600 hover:bg-slate-100">
            Reset
          </button>
        </div>
      </form>

      <ErrorText message={error} />
      {message && <p className="text-sm text-green-700">{message}</p>}
      {events.length === 0 && !error && <p className="text-slate-500">No events match.</p>}

      <ul className="grid gap-4 md:grid-cols-2">
        {events.map((event) => {
          const soldOut = event.seats_available === 0;
          const started = utcDate(event.starts_at).getTime() <= now;
          return (
            <li key={event.id} className="flex flex-col justify-between rounded-xl bg-white p-5 shadow">
              <div className="space-y-1">
                <div className="flex items-start justify-between gap-2">
                  <h2 className="text-lg font-semibold">{event.name}</h2>
                  <span className="rounded-full bg-indigo-50 px-2 py-0.5 text-xs text-indigo-700">{event.category}</span>
                </div>
                <p className="text-sm text-slate-600">{event.venue}</p>
                <p className="text-sm text-slate-600">{formatDate(event.starts_at)}</p>
                <p className="text-sm font-medium">
                  {formatPrice(event.price)} · {event.seats_available} seats left
                </p>
              </div>
              <button
                onClick={() => {
                  setMessage("");
                  setSelectedEvent(event);
                }}
                disabled={soldOut || started}
                className="mt-4 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-700 disabled:bg-slate-300"
              >
                {started ? "Event started" : soldOut ? "Sold out" : "Book tickets"}
              </button>
            </li>
          );
        })}
      </ul>

      {selectedEvent && (
        <BookingModal
          event={selectedEvent}
          now={now}
          onClose={() => setSelectedEvent(null)}
          onBooked={(text) => {
            setSelectedEvent(null);
            setMessage(text);
            load(search);
          }}
        />
      )}
    </section>
  );
}

function BookingModal({ event, now, onClose, onBooked }) {
  const [tickets, setTickets] = useState(1);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const count = Number(tickets);
  const valid = Number.isInteger(count) && count >= 1 && count <= event.seats_available;
  const started = utcDate(event.starts_at).getTime() <= now;

  async function confirm(e) {
    e.preventDefault();
    if (!valid || started || busy) return;
    setBusy(true);
    try {
      await api(`/events/${event.id}/book`, { method: "POST", body: { tickets: count } });
      onBooked(`Booked ${count} ticket(s) for ${event.name}.`);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="fixed inset-0 flex items-center justify-center bg-slate-900/40 p-4">
      <form onSubmit={confirm} className="w-full max-w-sm space-y-4 rounded-xl bg-white p-6 shadow-lg">
        <h2 className="text-lg font-semibold">Book {event.name}</h2>
        <label className="block text-sm">
          <span className="mb-1 block font-medium text-slate-700">Tickets (max {event.seats_available})</span>
          <input
            type="number"
            min="1"
            max={event.seats_available}
            value={tickets}
            onChange={(e) => { setTickets(e.target.value); setError(""); }}
            className="w-full rounded-lg border border-slate-300 px-3 py-2"
          />
        </label>
        <p className="text-sm text-slate-600">Total: {formatPrice(event.price * (valid ? count : 0))}</p>
        <ErrorText message={started ? "This event has already started." : error} />
        <div className="flex gap-3">
          <SubmitButton busy={busy} disabled={!valid || started}>Confirm</SubmitButton>
          <button type="button" disabled={busy} onClick={onClose} className="w-full rounded-lg border border-slate-300 px-4 py-2 text-slate-700">
            Cancel
          </button>
        </div>
      </form>
    </div>
  );
}
