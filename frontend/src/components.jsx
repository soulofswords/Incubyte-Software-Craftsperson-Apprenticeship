import { useEffect, useState } from "react";

export function Field({ label, type = "text", value, onChange, ...rest }) {
  return (
    <label className="block text-sm">
      <span className="mb-1 block font-medium text-slate-700">{label}</span>
      <input
        type={type}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className="w-full rounded-lg border border-slate-300 px-3 py-2 focus:border-indigo-500 focus:outline-none"
        {...rest}
      />
    </label>
  );
}

export function ErrorText({ message }) {
  if (!message) return null;
  return <p role="alert" className="text-sm text-red-600">{message}</p>;
}

export function SubmitButton({ busy, children, disabled, className = "" }) {
  return (
    <button
      type="submit"
      disabled={busy || disabled}
      className={`w-full rounded-lg bg-indigo-600 px-4 py-2 font-medium text-white hover:bg-indigo-700 disabled:cursor-not-allowed disabled:bg-slate-300 ${className}`}
    >
      {busy ? "Please wait..." : children}
    </button>
  );
}

export function formatDate(value) {
  return utcDate(value).toLocaleString();
}

export function utcDate(value) {
  return new Date(/(?:Z|[+-]\d{2}:\d{2})$/i.test(value) ? value : `${value}Z`);
}

export function useEventClock(items, startField) {
  const [now, setNow] = useState(Date.now);

  useEffect(() => {
    let nextStart = Infinity;
    for (const item of items) {
      const start = utcDate(item[startField]).getTime();
      if (start > now) nextStart = Math.min(nextStart, start);
    }
    if (!Number.isFinite(nextStart)) return;

    const delay = Math.min(Math.max(0, nextStart - Date.now()), 2_147_483_647);
    const timeout = setTimeout(() => setNow(Date.now()), delay);
    return () => clearTimeout(timeout);
  }, [items, now, startField]);

  return now;
}

export function formatPrice(value) {
  return `$${Number(value).toFixed(2)}`;
}
