import React, { useState } from "react";

export default function RecoverPassword({ email, resetToken, close }) {
  const [password, setPassword] = useState("");
  const [repeatPassword, setRepeatPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const API_URL = "/auth/reset-password/";

  const handleSubmit = async (e) => {
    e.preventDefault();

    setMessage("");
    setError("");

    if (password.length < 8) {
      return setError("Password must be at least 8 characters");
    }

    if (password !== repeatPassword) {
      return setError("Passwords do not match");
    }

    try {
      setLoading(true);

      const res = await fetch(API_URL, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          reset_token: resetToken,
          new_password: password,
          confirm_password: repeatPassword,
        }),
      });

      const data = await res.json();

      if (!res.ok) {
        throw new Error(data.detail || "Something went wrong");
      }

      setMessage("Password changed successfully 🎉");

      setTimeout(() => {
        close(); // يقفل ويرجع للـ login
      }, 1500);

    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="recover-overlay">
      <div className="recover-box">

        <h1>Recover Password</h1>

        <form onSubmit={handleSubmit}>
          <label>New Password</label>

          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="Enter new password"
          />

          <span className="hint">
            Minimum 8 characters
          </span>

          <label style={{ marginTop: "20px" }}>
            Confirm Password
          </label>

          <input
            type="password"
            value={repeatPassword}
            onChange={(e) => setRepeatPassword(e.target.value)}
            placeholder="Repeat password"
          />

          {message && <div className="success">{message}</div>}
          {error && <div className="error">{error}</div>}

          <button type="submit" disabled={loading}>
            {loading ? "Loading..." : "Reset Password"}
          </button>
        </form>

        <button
          onClick={close}
          style={{
            marginTop: "15px",
            background: "transparent",
            border: "none",
            color: "#888",
            cursor: "pointer"
          }}
        >
          Back to login
        </button>

      </div>

      <style>{`
        .recover-overlay{
          position:fixed;
          top:0;
          left:0;
          width:100%;
          height:100%;
          background:rgba(0,0,0,0.4);
          display:flex;
          align-items:center;
          justify-content:center;
          z-index:100000;
        }

        .recover-box{
          width:380px;
          background:#fff;
          padding:25px;
          border-radius:12px;
        }

        h1{
          font-size:22px;
          margin-bottom:15px;
        }

        label{
          display:block;
          font-size:13px;
          font-weight:600;
          margin-bottom:6px;
        }

        input{
          width:100%;
          padding:10px;
          border:1px solid #ddd;
          border-radius:6px;
          margin-bottom:8px;
        }

        .hint{
          font-size:12px;
          color:#888;
        }

        button{
          width:100%;
          padding:10px;
          background:#d0872e;
          color:#fff;
          border:none;
          border-radius:6px;
          margin-top:15px;
          cursor:pointer;
        }

        .success{
          margin-top:10px;
          color:green;
        }

        .error{
          margin-top:10px;
          color:red;
        }
      `}</style>
    </div>
  );
}