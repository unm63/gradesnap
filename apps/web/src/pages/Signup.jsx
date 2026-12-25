import { useMemo, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api, setSession } from "../api";

function strength(pw) {
  let n = 0;
  if (pw.length >= 8) n += 1;
  if (/[A-Z]/.test(pw) && /[a-z]/.test(pw)) n += 1;
  if (/\d/.test(pw)) n += 1;
  if (/[^A-Za-z0-9]/.test(pw)) n += 1;
  return n;
}

export default function Signup() {
  const nav = useNavigate();
  const [form, setForm] = useState({ email: "", password: "", display_name: "" });
  const [error, setError] = useState("");
  const s = useMemo(() => strength(form.password), [form.password]);

  async function submit(e) {
    e.preventDefault();
    setError("");
    if (form.password.length < 8) {
      setError("Password must be at least 8 characters.");
      return;
    }
    try {
      const data = await api.register(form);
      setSession(data);
      nav("/");
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div className="auth">
      <form className="card" onSubmit={submit}>
        <h1>Create account</h1>
        <p className="lead">Your assignments and scans stay isolated to your teacher account.</p>
        <label>Display name</label>
        <input value={form.display_name} onChange={(e) => setForm({ ...form, display_name: e.target.value })} required />
        <label>Email</label>
        <input type="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} required />
        <label>Password</label>
        <input type="password" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} required />
        <div className="strength" style={{ marginTop: 8 }}>
          <div style={{ width: `${s * 25}%` }} />
        </div>
        {error && <p className="error">{error}</p>}
        <div className="row" style={{ marginTop: 16 }}>
          <button type="submit">Sign up</button>
          <Link to="/login">I already have an account</Link>
        </div>
      </form>
    </div>
  );
}
