import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../auth.jsx";
import { ErrorText, Field, SubmitButton } from "../components.jsx";

export default function Account({ registering = false }) {
  const { login, register } = useAuth();
  const navigate = useNavigate();
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    const fields = new FormData(event.currentTarget);
    const email = fields.get("email");
    const password = fields.get("password");
    setError("");
    setBusy(true);
    try {
      if (registering) {
        await register(fields.get("name"), email, password);
      } else {
        await login(email, password);
      }
      navigate("/");
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} className="mx-auto max-w-sm space-y-4 rounded-xl bg-white p-6 shadow">
      <h1 className="text-xl font-semibold">{registering ? "Create account" : "Log in"}</h1>
      {registering && <Field label="Name" name="name" autoComplete="name" />}
      <Field label="Email" name="email" type="email" autoComplete="email" />
      <Field
        label={registering ? "Password (min 8 characters)" : "Password"}
        name="password"
        type="password"
        autoComplete={registering ? "new-password" : "current-password"}
      />
      <ErrorText message={error} />
      <SubmitButton busy={busy}>{registering ? "Register" : "Log in"}</SubmitButton>
      <p className="text-sm text-slate-500">
        {registering ? "Already registered?" : "No account?"}{" "}
        <Link to={registering ? "/login" : "/register"} className="text-indigo-600">
          {registering ? "Log in" : "Register"}
        </Link>
      </p>
    </form>
  );
}
