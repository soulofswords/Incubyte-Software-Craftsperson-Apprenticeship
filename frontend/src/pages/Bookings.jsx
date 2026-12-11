import { useEffect, useState } from "react";
import { api } from "../api.js";
import { ErrorText, formatDate, formatPrice, useEventClock, utcDate } from "../components.jsx";

export default function Bookings() {
  const [bookings, setBookings] = useState([]);
  const [error, setError] = useState("");
  const [cancellingId, setCancellingId] = useState(null);
  const now = useEventClock(bookings, "event_starts_at");

  async function load() {
    try {
      setBookings(await api("/bookings/me"));
    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {
    load();
  }, []);

  async function cancel(id) {
    setError("");
    setCancellingId(id);
    try {
      await api(`/bookings/${id}/cancel`, { method: "POST" });
      await load();
    } catch (err) {
      setError(err.message);
    } finally {
      setCancellingId(null);
    }
  }

  return (
    <section className="space-y-6">
      <h1 className="text-2xl font-semibold">My bookings</h1>
      <ErrorText message={error} />
      {bookings.length === 0 && !error && <p className="text-slate-500">You have no bookings yet.</p>}

      <ul className="space-y-3">
        {bookings.map((booking) => {
          const cancelled = booking.status === "cancelled";
          const canCancel = !cancelled && utcDate(booking.event_starts_at).getTime() > now;
          return (
            <li key={booking.id} className="flex flex-wrap items-center justify-between gap-3 rounded-xl bg-white p-4 shadow">
              <div className="space-y-1 text-sm">
                <p className="font-semibold">{booking.event_name}</p>
                <p className="text-slate-600">Booking #{booking.id} · {formatDate(booking.event_starts_at)}</p>
                <p className="text-slate-600">
                  {booking.tickets} ticket(s) · {formatPrice(booking.total_price)} · booked {formatDate(booking.booked_at)}
                </p>
                <span className={`inline-block rounded-full px-2 py-0.5 text-xs ${cancelled ? "bg-red-50 text-red-700" : "bg-green-50 text-green-700"}`}>
                  {booking.status}
                </span>
              </div>
              {canCancel && (
                <button disabled={cancellingId !== null} onClick={() => cancel(booking.id)} className="rounded-lg border border-red-300 px-3 py-1.5 text-sm text-red-700 hover:bg-red-50 disabled:opacity-50">
                  Cancel
                </button>
              )}
            </li>
          );
        })}
      </ul>
    </section>
  );
}
