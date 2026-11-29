
import { useState } from "react";

const API = "http://127.0.0.1:8000";

export default function Auth({ onLogin }) {
  const [isRegister, setIsRegister] = useState(false);
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      if (isRegister) {
        const registerResponse = await fetch(`${API}/api/auth/register`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            full_name: fullName,
            email,
            password
          })
        });

        const registerData = await registerResponse.json();

        if (!registerResponse.ok) {
          throw new Error(registerData.detail || "Registration failed");
        }
      }

      const response = await fetch(`${API}/api/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password })
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Login failed");
      }

      localStorage.setItem("edusaathi_token", data.access_token);
      onLogin(data.user);

    } catch (err) {
      setError(err.message || "Something went wrong");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div style={{
      minHeight: "100vh",
      display: "grid",
      placeItems: "center",
      background: "#090d19",
      color: "#edf0ff",
      padding: 20,
      fontFamily: "DM Sans, sans-serif"
    }}>
      <form onSubmit={handleSubmit} style={{
        width: "100%",
        maxWidth: 420,
        padding: 32,
        borderRadius: 20,
        background: "#141b2d",
        border: "1px solid #303951",
        boxSizing: "border-box"
      }}>
        <h1 style={{ marginBottom: 8 }}>
          EduSaathi<span style={{ color: "#a78bfa" }}>.AI</span>
        </h1>

        <p style={{ color: "#aab3ca", marginBottom: 28 }}>
          {isRegister
            ? "Create your student account"
            : "Welcome back! Login to continue."}
        </p>

        {isRegister && (
          <input
            required
            minLength={2}
            placeholder="Full Name"
            value={fullName}
            onChange={e => setFullName(e.target.value)}
            style={inputStyle}
          />
        )}

        <input
          required
          type="email"
          placeholder="Email Address"
          value={email}
          onChange={e => setEmail(e.target.value)}
          style={inputStyle}
        />

        <input
          required
          minLength={8}
          type="password"
          placeholder="Password (minimum 8 characters)"
          value={password}
          onChange={e => setPassword(e.target.value)}
          style={inputStyle}
        />

        {error && (
          <p style={{ color: "#fb7185", fontSize: 14 }}>{error}</p>
        )}

        <button type="submit" disabled={loading} style={{
          width: "100%",
          padding: 14,
          marginTop: 12,
          border: 0,
          borderRadius: 10,
          color: "white",
          background: "linear-gradient(90deg,#7656ed,#a855f7)",
          fontWeight: 700,
          cursor: "pointer"
        }}>
          {loading
            ? "Please wait..."
            : isRegister ? "Create Account" : "Login"}
        </button>

        <p style={{
          textAlign: "center",
          color: "#aab3ca",
          marginTop: 24
        }}>
          {isRegister ? "Already have an account?" : "New to EduSaathi AI?"}
          <button
            type="button"
            onClick={() => {
              setIsRegister(!isRegister);
              setError("");
            }}
            style={{
              background: "none",
              border: 0,
              color: "#b69aff",
              cursor: "pointer",
              marginLeft: 6
            }}
          >
            {isRegister ? "Login" : "Register"}
          </button>
        </p>
      </form>
    </div>
  );
}

const inputStyle = {
  width: "100%",
  boxSizing: "border-box",
  padding: 14,
  marginBottom: 14,
  borderRadius: 9,
  border: "1px solid #39445f",
  background: "#0d1425",
  color: "white",
  outline: "none"
};
