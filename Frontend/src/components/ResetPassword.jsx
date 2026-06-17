import React, { useState } from "react";
import { FaTimes } from "react-icons/fa";

export default function ResetPassword({ close, onSuccess }) {
  const [email, setEmail] = useState("");
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const API_URL = "/auth/forgot-password/";

  const handleSubmit = async (e) => {
    e.preventDefault();

    setLoading(true);
    setMessage("");
    setError("");

    try {
      const response = await fetch(API_URL, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ email }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.message || "Something went wrong");
      }

      setMessage(data.detail || "Reset link sent successfully");
      // Don't setEmail("") so we can pass it, or just use `email` var.
      setTimeout(() => {
        if (onSuccess) onSuccess(email);
      }, 1000);
    } catch (err) {
      setError(err.message || "Error occurred");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="reset-overlay">
      <div className="reset-box">

        {/* Close Button */}
        <FaTimes className="close-icon" onClick={close} />

        <h1>Password Reset</h1>

        <p>
          Provide the email address associated with your account to recover
          your password.
        </p>

        <form onSubmit={handleSubmit}>
          <label>
            Email <span>*</span>
          </label>

          <input
            type="email"
            placeholder="name@example.com"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />

          {message && <div className="success">{message}</div>}
          {error && <div className="error">{error}</div>}

          <button type="submit" disabled={loading}>
            {loading ? "Sending..." : "Reset Password"}
          </button>
        </form>
      </div>

      {/* Styles */}
      <style>{`
      .reset-overlay{
  position:fixed;
  top:0;
  left:0;
  width:100%;
  height:100%;
  background:rgba(0,0,0,0.4);
  display:flex;
  align-items:center;
  justify-content:center;
  z-index:100000; /* 🔥 أعلى من أي حاجة */
}

        .reset-box{
          width:350px;
          background:#fff;
          padding:25px;
          border-radius:10px;
          position:relative;
          box-shadow:0 10px 30px rgba(0,0,0,0.1);
        }

        .close-icon{
          position:absolute;
          top:15px;
          right:15px;
          cursor:pointer;
          font-size:16px;
          color:#555;
        }

        .reset-box h1{
          font-size:19px;
          font-weight:700;
          color:#2f2f2f;
          margin-bottom:6px;
        }

        .reset-box p{
          font-size:13px;
          color:#7b7b7b;
          margin-bottom:20px;
          font-weight:600;
        }

        .reset-box label{
          display:block;
          font-size:13px;
          font-weight:600;
          margin-bottom:6px;
          color:#404040;
        }

        .reset-box label span{
          color:#d94b4b;
        }

        .reset-box input{
          width:100%;
          height:42px;
          border:1px solid #d8d8d8;
          border-radius:4px;
          padding:0 14px;
          font-size:13px;
          margin-bottom:14px;
          outline:none;
        }

        .reset-box input:focus{
          border-color:#156ef3;
        }

        .reset-box button{
          width:100%;
          height:35px;
          border:none;
          border-radius:4px;
          background:#d0872ec1;
          color:#fff;
          font-size:13px;
          font-weight:600;
          cursor:pointer;
        }

        .reset-box button:hover{
          background:#d58804a5;
        }

        .reset-box button:disabled{
          opacity:0.7;
          cursor:not-allowed;
        }

        .success{
          background:#e8f7ee;
          color:#1f7a43;
          border:1px solid #b7e4c7;
          padding:10px;
          border-radius:4px;
          font-size:13px;
          margin-bottom:10px;
        }

        .error{
          background:#ffe9e9;
          color:#d93025;
          border:1px solid #ffb8b8;
          padding:10px;
          border-radius:4px;
          font-size:13px;
          margin-bottom:10px;
        }
      `}</style>
    </div>
  );
}