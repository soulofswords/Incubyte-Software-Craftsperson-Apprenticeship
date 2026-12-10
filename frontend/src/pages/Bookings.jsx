import { useEffect, useState } from "react";
import { api } from "../api.js";
import { ErrorText, formatDate, formatPrice } from "../components.jsx";

export default function Bookings() {
  const [bookings, setBookings] = useState([]);
  const [error, setError] = useState("");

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
    try {
      await api(`/bookings/${id}/cancel`, { method: "POST" });
      load();
    } catch (err) {
      setError(err.message);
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
          return (
            <li key={booking.id} className="flex items-center justify-between rounded-xl bg-white p-4 shadow">
              <div className="space-y-1 text-sm">
                <p className="font-semibold">Booking #{booking.id} · Event #{booking.event_id}</p>
                <p className="text-slate-600">
                  {booking.tickets} ticket(s) · {formatPrice(booking.total_price)} · booked {formatDate(booking.booked_at)}
                </p>
                <span className={`inline-block rounded-full px-2 py-0.5 text-xs ${cancelled ? "bg-red-50 text-red-700" : "bg-green-50 text-green-700"}`}>
                  {booking.status}
                </span>
              </div>
              {!cancelled && (
                <button onClick={() => cancel(booking.id)} className="rounded-lg border border-red-300 px-3 py-1.5 text-sm text-red-700 hover:bg-red-50">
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
