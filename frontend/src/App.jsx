import { Link, Navigate, Route, Routes } from "react-router-dom";
import { useAuth } from "./auth.jsx";
import Login from "./pages/Login.jsx";
import Register from "./pages/Register.jsx";
import Events from "./pages/Events.jsx";
import Bookings from "./pages/Bookings.jsx";
import Admin from "./pages/Admin.jsx";

function Protected({ children, adminOnly = false }) {
  const { user, isAdmin } = useAuth();
  if (!user) return <Navigate to="/login" replace />;
  if (adminOnly && !isAdmin) return <Navigate to="/" replace />;
  return children;
}

function NavBar() {
  const { user, isAdmin, logout } = useAuth();
  if (!user) return null;
  const link = "text-sm font-medium text-slate-600 hover:text-slate-900";
  return (
    <header className="bg-white shadow-sm">
      <nav className="mx-auto flex max-w-5xl flex-wrap items-center justify-between gap-3 px-4 py-3">
        <div className="flex flex-wrap items-center gap-4 sm:gap-6">
          <Link to="/" className="font-semibold text-indigo-600">Event Tickets</Link>
          <Link to="/bookings" className={link}>My bookings</Link>
          {isAdmin && <Link to="/admin" className={link}>Admin</Link>}
        </div>
        <div className="flex min-w-0 items-center gap-4">
          <span className="text-sm text-slate-500">{user.name}</span>
          <button onClick={logout} className="text-sm font-medium text-slate-600 hover:text-slate-900">
            Log out
          </button>
        </div>
      </nav>
    </header>
  );
}

export default function App() {
  return (
    <>
      <NavBar />
      <main className="mx-auto max-w-5xl px-4 py-8">
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/" element={<Protected><Events /></Protected>} />
          <Route path="/bookings" element={<Protected><Bookings /></Protected>} />
          <Route path="/admin" element={<Protected adminOnly><Admin /></Protected>} />
        </Routes>
      </main>
    </>
  );
}
