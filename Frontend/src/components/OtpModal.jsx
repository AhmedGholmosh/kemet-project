import { useState, useRef, useEffect } from "react";
import { FaTimes } from "react-icons/fa";

/**
 * OtpModal
 *
 * Props:
 *   close()       — called when user dismisses the modal
 *   email         — the email address that was registered
 *   onSuccess({ userId, access, refresh })
 *                 — called after a successful OTP verification
 *                   so the parent can move to the interests step
 */
function OtpModal({ close, email, onSuccess, isReset }) {
  // 5 digits (backend: min_length=5, max_length=5)
  const [code, setCode] = useState(["", "", "", "", ""]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [resendMsg, setResendMsg] = useState("");
  const [countdown, setCountdown] = useState(0); // seconds until resend is allowed

  const inputsRef = useRef([]);

  // ── Countdown timer for resend ─────────────────────────────────────────────
  useEffect(() => {
    if (countdown <= 0) return;
    const timer = setTimeout(() => setCountdown((c) => c - 1), 1000);
    return () => clearTimeout(timer);
  }, [countdown]);

  // ── Input handlers ─────────────────────────────────────────────────────────

  const handleChange = (value, index) => {
    if (!/^\d?$/.test(value)) return; // digits only

    const newCode = [...code];
    newCode[index] = value;
    setCode(newCode);
    setError("");

    if (value && index < 4) {
      inputsRef.current[index + 1]?.focus();
    }
  };

  const handleKeyDown = (e, index) => {
    if (e.key === "Backspace" && !code[index] && index > 0) {
      inputsRef.current[index - 1]?.focus();
    }
  };

  const handlePaste = (e) => {
    const pasted = e.clipboardData.getData("text").trim();
    if (/^\d{5}$/.test(pasted)) {
      setCode(pasted.split(""));
      inputsRef.current[4]?.focus();
    }
    e.preventDefault();
  };

  const isComplete = code.every((n) => n !== "");

  // ── Verify OTP ─────────────────────────────────────────────────────────────

  const handleVerify = async () => {
    if (!isComplete) return;
    setLoading(true);
    setError("");

    try {
      const url = isReset ? "/auth/forgot-password/verify-otp/" : "/auth/verify-otp/";
      const res = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, otp: code.join("") }),
      });

      const data = await res.json();

      if (!res.ok) {
        // { detail: "Invalid OTP. Please try again." }
        setError(data.detail || "Invalid OTP. Please try again.");
        return;
      }

      // ✅ Verified — pass tokens + user_id back to parent
      if (isReset) {
        onSuccess(data.reset_token);
      } else {
        onSuccess({
          userId:  data.user_id,
          access:  data.access,
          refresh: data.refresh,
        });
      }
    } catch {
      setError("Network error. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  // ── Resend OTP ─────────────────────────────────────────────────────────────
  // The backend re-sends OTP by calling /auth/signup/ again with the
  // same data (which is still cached in Redis). There is no dedicated
  // resend endpoint, so we just ask the user to go back and resubmit.
  // However, we keep a UI "Resend Code" button that informs the user.

  const handleResend = async () => {
    if (countdown > 0) return;
    setResendMsg("");
    setError("");

    try {
      // There is no /auth/resend-otp/ endpoint — the backend re-initiates
      // via /auth/signup/ with the same payload (Redis still has the data
      // for 5 min). Since we don't store full form data here, we tell the
      // user to restart signup if OTP expires.
      setResendMsg(
        "Please close this modal and re-submit the registration form to get a new code."
      );
      setCountdown(60); // prevent spam
    } catch {
      setResendMsg("Could not resend. Please try again.");
    }
  };

  // ── Render ─────────────────────────────────────────────────────────────────

  return (
    <div className="otp-card-continer active">
      <div className="modal">
        <FaTimes className="close-icon" onClick={close} />
      </div>

      <div className="otp-card">
        <h1>OTP Verification</h1>

        <p style={{ fontSize: "14px", color: "#666", marginBottom: "20px" }}>
          Enter the 5-digit code sent to{" "}
          <strong style={{ textTransform: "none" }}>{email}</strong>
        </p>

        <div className="otp-card-inputs" onPaste={handlePaste}>
          {code.map((num, i) => (
            <input
              key={i}
              id={`otp-input-${i}`}
              maxLength="1"
              inputMode="numeric"
              value={num}
              ref={(el) => (inputsRef.current[i] = el)}
              onChange={(e) => handleChange(e.target.value, i)}
              onKeyDown={(e) => handleKeyDown(e, i)}
              style={{
                border: error ? "2px solid #e74c3c" : undefined,
              }}
            />
          ))}
        </div>

        {error && (
          <p style={{ color: "#e74c3c", marginTop: "10px", fontSize: "14px" }}>
            {error}
          </p>
        )}

        {resendMsg && (
          <p style={{ color: "#d0872e", marginTop: "10px", fontSize: "13px" }}>
            {resendMsg}
          </p>
        )}

        <button
          id="otp-verify-btn"
          onClick={handleVerify}
          disabled={!isComplete || loading}
          style={{ marginTop: "20px" }}
        >
          {loading ? "Verifying…" : "VERIFY"}
        </button>

        <p
          id="otp-resend-btn"
          style={{
            marginTop: "14px",
            cursor: countdown > 0 ? "default" : "pointer",
            color: countdown > 0 ? "#aaa" : "#d0872e",
            fontSize: "14px",
          }}
          onClick={handleResend}
        >
          {countdown > 0 ? `Resend available in ${countdown}s` : "Resend Code"}
        </p>
      </div>
    </div>
  );
}

export default OtpModal;