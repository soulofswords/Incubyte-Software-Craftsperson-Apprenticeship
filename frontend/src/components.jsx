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
  return new Date(value + "Z").toLocaleString();
}

export function formatPrice(value) {
  return `$${Number(value).toFixed(2)}`;
}
