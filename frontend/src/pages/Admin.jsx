import { useEffect, useState } from "react";
import { api } from "../api.js";
import { ErrorText, SubmitButton, formatDate, formatPrice, utcDate } from "../components.jsx";

const BLANK_EVENT = { code: "", name: "", venue: "", category: "", starts_at: "", price: "", seats_available: "" };

export default function Admin() {
  const [events, setEvents] = useState([]);
  const [form, setForm] = useState(BLANK_EVENT);
  const [editing, setEditing] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function load() {
    try {
      setEvents(await api("/events/manage"));
    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {
    load();
  }, []);

  function payload() {
    const changes = Object.fromEntries(
      Object.entries(form).filter(([key, value]) => !editing || value !== editing.form[key]),
    );
    if ("starts_at" in changes) changes.starts_at = new Date(changes.starts_at).toISOString();
    if ("price" in changes) changes.price = Number(changes.price);
    if ("seats_available" in changes) changes.seats_available = Number(changes.seats_available);
    return changes;
  }

  async function saveEvent(event) {
    event.preventDefault();
    setError("");
    setBusy(true);
    try {
      await api(editing ? `/events/${editing.id}` : "/events", {
        method: editing ? "PUT" : "POST",
        body: payload(),
      });
      resetForm();
      await load();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  function resetForm() {
    setForm(BLANK_EVENT);
    setEditing(null);
  }

  function startEdit(ev) {
    const startsAt = utcDate(ev.starts_at);
    const localStart = new Date(startsAt.getTime() - startsAt.getTimezoneOffset() * 60_000);
    const initialForm = {
      code: ev.code,
      name: ev.name,
      venue: ev.venue,
      category: ev.category,
      starts_at: localStart.toISOString().slice(0, 16),
      price: String(ev.price),
      seats_available: String(ev.seats_available),
    };
    setEditing({ id: ev.id, form: initialForm });
    setForm(initialForm);
  }

  async function remove(id) {
    if (!window.confirm("Delete this event and its bookings?")) return;
    setError("");
    try {
      await api(`/events/${id}`, { method: "DELETE" });
      load();
    } catch (err) {
      setError(err.message);
    }
  }

  async function addSeats(event, id) {
    event.preventDefault();
    const seatForm = event.currentTarget;
    const seats = Number(new FormData(seatForm).get("seats"));
    setError("");
    try {
      await api(`/events/${id}/add-seats`, { method: "POST", body: { seats } });
      seatForm.reset();
      await load();
    } catch (err) {
      setError(err.message);
    }
  }

  const fields = [
    ["code", "Code"], ["name", "Name"], ["venue", "Venue"], ["category", "Category"],
    ["starts_at", "Starts at", "datetime-local"], ["price", "Price", "number"], ["seats_available", "Seats", "number"],
  ];

  return (
    <section className="space-y-8">
      <h1 className="text-2xl font-semibold">Admin · Events</h1>

      <form onSubmit={saveEvent} className="grid grid-cols-2 gap-3 rounded-xl bg-white p-5 shadow md:grid-cols-4">
        {fields.map(([key, label, type = "text"]) => (
          <label key={key} className="min-w-0 text-xs font-medium text-slate-600">
            {label}
            <input
              type={type}
              required
              step={key === "price" ? "0.01" : undefined}
              min={type === "number" ? "0" : undefined}
              value={form[key]}
              onChange={(e) => setForm({ ...form, [key]: e.target.value })}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </label>
        ))}
        <div className="col-span-2 flex items-end gap-2 md:col-span-4">
          <SubmitButton busy={busy} className="!w-auto px-6">
            {editing ? "Save event" : "Create event"}
          </SubmitButton>
          {editing && (
            <button type="button" onClick={resetForm} className="rounded-lg px-3 py-2 text-sm text-slate-600 hover:bg-slate-100">
              Cancel edit
            </button>
          )}
        </div>
      </form>

      <ErrorText message={error} />

      <ul className="space-y-3">
        {events.map((ev) => (
          <li key={ev.id} className="flex flex-col gap-3 rounded-xl bg-white p-4 shadow md:flex-row md:items-center md:justify-between">
            <div className="text-sm">
              <p className="font-semibold">{ev.name} <span className="font-normal text-slate-500">({ev.code})</span></p>
              <p className="text-slate-600">
                {ev.venue} · {formatDate(ev.starts_at)} · {formatPrice(ev.price)} · {ev.seats_available} seats
              </p>
            </div>
            <form onSubmit={(event) => addSeats(event, ev.id)} className="flex flex-wrap items-center gap-2 text-sm">
              <input
                name="seats"
                type="number"
                min="1"
                required
                placeholder="Seats"
                aria-label={`Seats to add for ${ev.name}`}
                className="w-20 rounded-lg border border-slate-300 px-2 py-1"
              />
              <button type="submit" className="rounded-lg border border-slate-300 px-3 py-1 hover:bg-slate-50">Add seats</button>
              <button type="button" onClick={() => startEdit(ev)} className="rounded-lg border border-slate-300 px-3 py-1 hover:bg-slate-50">Edit</button>
              <button type="button" onClick={() => remove(ev.id)} className="rounded-lg border border-red-300 px-3 py-1 text-red-700 hover:bg-red-50">Delete</button>
            </form>
          </li>
        ))}
      </ul>
    </section>
  );
}
