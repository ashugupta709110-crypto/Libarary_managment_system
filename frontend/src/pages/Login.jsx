import { useState } from "react";
import api from "../api";

const spines = [
  { h: 150, c: "#2dd4bf" }, { h: 190, c: "#0f766e" }, { h: 130, c: "#f4b942" },
  { h: 200, c: "#e76f51" }, { h: 160, c: "#8ecae6" }, { h: 180, c: "#c77dff" },
  { h: 140, c: "#a7c957" }, { h: 205, c: "#2dd4bf" }, { h: 170, c: "#f4b942" },
  { h: 135, c: "#e76f51" }, { h: 190, c: "#8ecae6" }, { h: 155, c: "#0f766e" },
];

export default function Login({ onLogin }) {
  const [mode, setMode] = useState("login"); // login | forgot | reset
  const [form, setForm] = useState({ username: "", password: "" });
  const [identifier, setIdentifier] = useState("");
  const [reset, setReset] = useState({ otp: "", password: "", confirm: "" });
  const [show, setShow] = useState(false);
  const [error, setError] = useState("");
  const [info, setInfo] = useState("");
  const [loading, setLoading] = useState(false);

  const go = (m) => { setMode(m); setError(""); setInfo(""); };

  const login = async (e) => {
    e.preventDefault();
    setError(""); setInfo(""); setLoading(true);
    try {
      const r = await api.post("/login", form);
      localStorage.setItem("token", r.data.token);
      localStorage.setItem("name", r.data.name);
      onLogin();
    } catch (err) {
      setError(err.response?.data?.error || "Could not connect to the server");
    } finally {
      setLoading(false);
    }
  };

  const sendOtp = async (e) => {
    e.preventDefault();
    setError(""); setLoading(true);
    try {
      const r = await api.post("/forgot-password", { identifier });
      setMode("reset");
      setInfo(r.data.message);
    } catch (err) {
      setError(err.response?.data?.error || "Could not connect to the server");
    } finally {
      setLoading(false);
    }
  };

  const resetPassword = async (e) => {
    e.preventDefault();
    setError("");
    if (reset.password !== reset.confirm) return setError("The two passwords do not match");
    setLoading(true);
    try {
      const r = await api.post("/reset-password", {
        identifier, otp: reset.otp, new_password: reset.password,
      });
      setReset({ otp: "", password: "", confirm: "" });
      setMode("login");
      setInfo(r.data.message);
    } catch (err) {
      setError(err.response?.data?.error || "Could not connect to the server");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth">
      <section className="auth-art">
        <div>
          <p className="auth-brand">Central Library</p>
          <h1>Every book in its place.</h1>
          <p className="auth-sub">Manage books, members, issues and fines from one desk.</p>
        </div>
        <div className="shelf" aria-hidden="true">
          {spines.map((s, i) => (
            <span key={i} className="spine" style={{ height: s.h, background: s.c, "--i": i }} />
          ))}
        </div>
      </section>

      <section className="auth-panel">
        <div className="auth-card">
          {mode === "login" && (
            <>
              <h2>Welcome back</h2>
              <p className="auth-hint">Sign in with your librarian account.</p>
              <form onSubmit={login}>
                <label>Username
                  <input autoFocus required autoComplete="username" placeholder="Enter your username"
                    value={form.username} onChange={(e) => setForm({ ...form, username: e.target.value })} />
                </label>
                <label>Password
                  <div className="pw">
                    <input required type={show ? "text" : "password"} autoComplete="current-password"
                      placeholder="Enter your password" value={form.password}
                      onChange={(e) => setForm({ ...form, password: e.target.value })} />
                    <button type="button" className="pw-toggle" onClick={() => setShow(!show)}>
                      {show ? "Hide" : "Show"}
                    </button>
                  </div>
                </label>
                {info && <p className="auth-info">{info}</p>}
                {error && <p className="auth-error" role="alert">{error}</p>}
                <button className="btn auth-btn" disabled={loading}>{loading ? "Signing in..." : "Sign in"}</button>
                <button type="button" className="auth-link" onClick={() => go("forgot")}>Forgot password?</button>
              </form>
            </>
          )}

          {mode === "forgot" && (
            <>
              <h2>Forgot password</h2>
              <p className="auth-hint">Enter your username or email. We will send a 6 digit OTP to your email.</p>
              <form onSubmit={sendOtp}>
                <label>Username or email
                  <input autoFocus required placeholder="Enter your username or email"
                    value={identifier} onChange={(e) => setIdentifier(e.target.value)} />
                </label>
                {error && <p className="auth-error" role="alert">{error}</p>}
                <button className="btn auth-btn" disabled={loading}>{loading ? "Sending..." : "Send OTP"}</button>
                <button type="button" className="auth-link" onClick={() => go("login")}>Back to sign in</button>
              </form>
            </>
          )}

          {mode === "reset" && (
            <>
              <h2>Reset password</h2>
              <p className="auth-hint">Enter the OTP and choose a new password.</p>
              <form onSubmit={resetPassword}>
                {info && <p className="auth-info">{info}</p>}
                <label>OTP
                  <input autoFocus required inputMode="numeric" maxLength={6} placeholder="6 digit OTP"
                    value={reset.otp} onChange={(e) => setReset({ ...reset, otp: e.target.value })} />
                </label>
                <label>New password
                  <input required type="password" minLength={6} placeholder="At least 6 characters"
                    value={reset.password} onChange={(e) => setReset({ ...reset, password: e.target.value })} />
                </label>
                <label>Confirm new password
                  <input required type="password" minLength={6} placeholder="Type it again"
                    value={reset.confirm} onChange={(e) => setReset({ ...reset, confirm: e.target.value })} />
                </label>
                {error && <p className="auth-error" role="alert">{error}</p>}
                <button className="btn auth-btn" disabled={loading}>{loading ? "Saving..." : "Change password"}</button>
                <button type="button" className="auth-link" onClick={() => go("forgot")}>Send a new OTP</button>
              </form>
            </>
          )}
        </div>
      </section>
    </div>
  );
}