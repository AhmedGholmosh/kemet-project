import { useState } from "react";
import OtpModal from "./OtpModal";
import InterestsModal from "./InterestsModal";
import ResetPassword from "./ResetPassword";       // 🆕 ADDED
import RecoverPassword from "./RecoverPassword";   // 🆕 ADDED
import { FaTimes } from "react-icons/fa";

// ─── helpers ────────────────────────────────────────────────────────────────

function parseDRFErrors(data) {
  if (!data || typeof data !== "object") return {};
  const out = {};
  for (const [key, val] of Object.entries(data)) {
    out[key] = Array.isArray(val) ? val.join(" ") : String(val);
  }
  return out;
}

// ─── component ──────────────────────────────────────────────────────────────

function AuthModal({ close }) {
  const [active, setActive] = useState(false);

  const [showOtp, setShowOtp] = useState(false);
  const [showInterests, setShowInterests] = useState(false);

  const [loading, setLoading] = useState(false);

  const [loginData, setLoginData] = useState({ email: "", password: "" });
  const [loginErrors, setLoginErrors] = useState({});

  const [registerData, setRegisterData] = useState({ email: "", password: "" });
  const [registerErrors, setRegisterErrors] = useState({});

  const [pendingEmail, setPendingEmail] = useState("");
  const [pendingUserId, setPendingUserId] = useState(null);

  // ─────────────────────────────────────────────
  // 🆕 RESET PASSWORD FLOW (ADDED)
  // ─────────────────────────────────────────────

  const [showReset, setShowReset] = useState(false);
  const [showResetOtp, setShowResetOtp] = useState(false);
  const [showRecover, setShowRecover] = useState(false);
  const [resetEmail, setResetEmail] = useState("");
  const [resetToken, setResetToken] = useState("");

  const startResetFlow = (email) => {
    setResetEmail(email);
    setShowReset(false);
    setShowResetOtp(true);
  };

  const handleResetOtpSuccess = (token) => {
    setResetToken(token);
    setShowResetOtp(false);
    setShowRecover(true);
  };

  const finishRecover = () => {
    setShowRecover(false);
    setResetEmail("");
  };

  // ─────────────────────────────────────────────
  // LOGIN
  // ─────────────────────────────────────────────

  const handleLoginChange = (e) => {
    setLoginData({ ...loginData, [e.target.name]: e.target.value });
    setLoginErrors((prev) => ({ ...prev, [e.target.name]: "", detail: "" }));
  };

  const handleLoginSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setLoginErrors({});

    try {
      const res = await fetch("/auth/signin/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          email: loginData.email,
          password: loginData.password,
        }),
      });

      const data = await res.json();

      if (!res.ok) {
        setLoginErrors(parseDRFErrors(data));
        return;
      }

      localStorage.setItem("token", data.access);
      localStorage.setItem("refresh_token", data.refresh);
      localStorage.setItem("user_id", data.user_id);
      localStorage.setItem("username", data.name);

      close();

      if (data.redirect_to === "admin") {
        window.location.href = "/admin";
      } else {
        window.location.reload();
      }
    } catch {
      setLoginErrors({ detail: "Network error. Please try again." });
    } finally {
      setLoading(false);
    }
  };

  // ─────────────────────────────────────────────
  // REGISTER
  // ─────────────────────────────────────────────

  const handleRegisterChange = (e) => {
    setRegisterData({ ...registerData, [e.target.name]: e.target.value });
    setRegisterErrors((prev) => ({ ...prev, [e.target.name]: "", detail: "" }));
  };

  // ─────────────────────────────────────────────
  // OTP (SIGNUP)
  // ─────────────────────────────────────────────

  const handleOtpSuccess = ({ userId, access, refresh }) => {
    localStorage.setItem("token", access);
    localStorage.setItem("refresh_token", refresh);
    localStorage.setItem("user_id", userId);
    setShowOtp(false);
    setPendingUserId(userId);
    setShowInterests(true);
  };

  const handleInterestsDone = () => {
    setShowInterests(false);
    close();
    window.location.reload();
  };

  // ─────────────────────────────────────────────
  // RENDER
  // ─────────────────────────────────────────────

  return (
    <>
      <div className="container-box active">
        <div className="modal">
          <FaTimes className="close-icon" onClick={close} />
        </div>

        <div className={`container ${active ? "active" : ""}`}>

          {/* ═══════════════ LOGIN ═══════════════ */}
          <div className="form-box login">
            <form onSubmit={handleLoginSubmit} noValidate>
              <h1>LOGIN</h1>

              <div className="input-box">
                <input
                  id="login-email"
                  type="email"
                  name="email"
                  placeholder="Email address"
                  required
                  value={loginData.email}
                  onChange={handleLoginChange}
                  autoComplete="email"
                  autoCapitalize="none"
                  autoCorrect="off"
                  spellCheck={false}
                />
                {loginErrors.email && (
                  <p className="field-error">{loginErrors.email}</p>
                )}
              </div>

              <div className="input-box">
                <input
                  id="login-password"
                  type="password"
                  name="password"
                  placeholder="Password"
                  required
                  value={loginData.password}
                  onChange={handleLoginChange}
                  autoComplete="current-password"
                />
                {loginErrors.password && (
                  <p className="field-error">{loginErrors.password}</p>
                )}
              </div>

              {/* 🆕 FORGOT PASSWORD LINK (ADDED) */}
              <div style={{ textAlign: "left", marginBottom: "6px" }}>
                <a
                  href="/forgot-password"
                  style={{
                    fontSize: "13px",
                    color: "#666",
                    textDecoration: "none",
                    margin: "3px 0",
                    display: "inline-block",
                  }}
                  onClick={(e) => {
                    e.preventDefault();
                    setShowReset(true);
                  }}
                >
                  Forgot Password?
                </a>
              </div>

              {loginErrors.detail && (
                <p className="field-error" style={{ marginBottom: "8px" }}>
                  {loginErrors.detail}
                </p>
              )}

              <button
                id="login-submit-btn"
                type="submit"
                className="btn"
                disabled={loading}
              >
                {loading ? "Please wait…" : "LOGIN"}
              </button>
            </form>
          </div>

          {/* ═══════════════ REGISTER (slide panel) ═══════════════ */}
          <div className="form-box register">
            <form
              onSubmit={(e) => {
                e.preventDefault();
                setActive(false);
              }}
            >
              <h1>REGISTRATION</h1>
              <p style={{ fontSize: "14px", marginBottom: "16px", color: "#666" }}>
                Click <strong>REGISTER</strong> to open the full sign-up form.
              </p>

              {registerErrors.detail && (
                <p className="field-error" style={{ marginBottom: "8px" }}>
                  {registerErrors.detail}
                </p>
              )}

              <button
                id="open-signup-btn"
                type="button"
                className="btn"
                onClick={() => {
                  close();
                  window.dispatchEvent(new CustomEvent("open-signup"));
                }}
              >
                REGISTER
              </button>
            </form>
          </div>

          {/* ═══════════════ TOGGLE PANEL ═══════════════ */}
          <div className="toggle-box">
            <div className="toggle-panel toggle-left">
              <h1>Hello, Welcome!</h1>
              <p>Don't have an account?</p>
              <button
                id="toggle-register-btn"
                className="btn register-btn"
                onClick={() => {
                  setLoginErrors({});
                  setActive(true);
                }}
              >
                REGISTER
              </button>
            </div>

            <div className="toggle-panel toggle-right">
              <h1>Welcome Back!</h1>
              <p>Already have an account?</p>
              <button
                id="toggle-login-btn"
                className="btn login-btn"
                onClick={() => {
                  setRegisterErrors({});
                  setActive(false);
                }}
              >
                LOGIN
              </button>
            </div>
          </div>

        </div>
      </div>

      {/* ─────────────────────────────────────────────
          🆕 RESET PASSWORD FLOW (ADDED)
      ───────────────────────────────────────────── */}

      {showReset && (
        <ResetPassword
          close={() => setShowReset(false)}
          onSuccess={(email) => startResetFlow(email)}
        />
      )}

      {showResetOtp && (
        <OtpModal
          email={resetEmail}
          isReset={true}
          close={() => setShowResetOtp(false)}
          onSuccess={handleResetOtpSuccess}
        />
      )}

      {showRecover && (
        <RecoverPassword
          email={resetEmail}
          resetToken={resetToken}
          close={finishRecover}
        />
      )}

      {/* ─── OTP Modal (Signup) ─── */}
      {showOtp && (
        <OtpModal
          close={() => setShowOtp(false)}
          email={pendingEmail}
          onSuccess={handleOtpSuccess}
        />
      )}

      {/* ─── Interests Modal ─── */}
      {showInterests && (
        <InterestsModal
          userId={pendingUserId}
          onDone={handleInterestsDone}
        />
      )}
    </>
  );
}

export default AuthModal;
