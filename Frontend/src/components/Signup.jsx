import { useState, useEffect } from "react";
import Select from "react-select";
import {
  FaUser,
  FaLock,
  FaCalendarAlt,
  FaEnvelope,
  FaGlobe,
  FaEye,
  FaEyeSlash,
  FaTimes,
} from "react-icons/fa";
import OtpModal from "./OtpModal";
import InterestsModal from "./InterestsModal";
import "./signup.css";

// ─── helpers ────────────────────────────────────────────────────────────────

/** Map DRF error response → { fieldName: "error message" } */
function parseDRFErrors(data) {
  if (!data || typeof data !== "object") return {};
  const out = {};
  for (const [key, val] of Object.entries(data)) {
    out[key] = Array.isArray(val) ? val.join(" ") : String(val);
  }
  return out;
}

function passwordStrengthLabel(value) {
  if (!value) return "";
  if (value.match(/(?=.*[A-Z])(?=.*\d)(?=.*[a-z])(?=.*[@$!%*?&]).{8,}/))
    return "Strong";
  if (value.match(/(?=.*[A-Z])(?=.*\d)(?=.*[a-z]).{6,}/)) return "Medium";
  return "Weak";
}

// ─── component ──────────────────────────────────────────────────────────────

/**
 * SignupModal
 *
 * Full 3-step registration flow:
 *   Step 1 — form fields  →  POST /auth/signup/
 *   Step 2 — OTP entry    →  POST /auth/verify-otp/
 *   Step 3 — interests    →  POST /auth/interests/
 *
 * Props:
 *   close() — called after the flow is fully completed or dismissed
 */
export default function SignupModal({ close }) {
  // ── Stage tracking ─────────────────────────────────────────────────────────
  // "form"      → show the registration form
  // "otp"       → show OtpModal
  // "interests" → show InterestsModal
  const [stage, setStage] = useState("form");

  // After OTP verified, we store these to pass to InterestsModal
  const [pendingUserId, setPendingUserId] = useState(null);

  // ── Nationalities dropdown ─────────────────────────────────────────────────
  const [nationalities, setNationalities] = useState([]);  // raw API data
  const [natOptions, setNatOptions] = useState([]);  // react-select options
  const [natLoading, setNatLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      // ── Strategy: try the Django backend first (has correct NationalityIDs).
      //    If Django is unreachable, fall back to restcountries.com so the
      //    dropdown is never empty.
      try {
        const res = await fetch("/auth/nationalities/");
        if (!res.ok) throw new Error("Backend returned non-OK");
        const data = await res.json();
        setNationalities(data);
        setNatOptions(
          data.map((n) => ({
            value: n.NationalityID,
            label: n.Nationality_Name,
          }))
        );
      } catch {
        // Fallback — external public API
        try {
          const res = await fetch(
            "https://restcountries.com/v3.1/all?fields=name,demonyms"
          );
          const countries = await res.json();
          const opts = countries
            .map((c) => {
              const demonym = c.demonyms?.eng?.m || c.name?.common || "";
              return demonym ? { value: null, label: demonym } : null;
            })
            .filter(Boolean)
            .sort((a, b) => a.label.localeCompare(b.label));
          // Deduplicate labels (some countries share a demonym)
          const seen = new Set();
          const unique = opts.filter((o) => {
            if (seen.has(o.label)) return false;
            seen.add(o.label);
            return true;
          });
          setNatOptions(unique);
        } catch {
          // Both sources failed — dropdown stays empty (non-fatal)
        }
      } finally {
        setNatLoading(false);
      }
    };
    load();
  }, []);

  // ── Form state ─────────────────────────────────────────────────────────────
  const [formData, setFormData] = useState({
    firstName: "",
    lastName: "",
    email: "",
    username: "",
    birth_date: "",   // YYYY-MM-DD, optional
    nationality_id: null, // NationalityID integer, optional
    password: "",
    confirm_password: "",
  });

  const [errors, setErrors] = useState({});
  const [showPassword, setShowPassword] = useState(false);
  const [showRepeat, setShowRepeat] = useState(false);
  const [loading, setLoading] = useState(false);
  const [calculatedAge, setCalculatedAge] = useState("");

  // ── Input handlers ─────────────────────────────────────────────────────────

  const handleChange = (e) => {
    const { name, value } = e.target;

    // Calculate age from birth_date
    if (name === "birth_date") {
      const bd = new Date(value);
      const now = new Date();
      let age = now.getFullYear() - bd.getFullYear();
      const m = now.getMonth() - bd.getMonth();
      if (m < 0 || (m === 0 && now.getDate() < bd.getDate())) age--;
      setCalculatedAge(age >= 0 ? age : "");
    }

    // Always store email in lowercase — guards against CSS text-transform
    // or mobile OS auto-capitalisation that may affect the displayed value.
    const normalised = name === "email" ? value.toLowerCase() : value;
    setFormData((prev) => ({ ...prev, [name]: normalised }));
    setErrors((prev) => ({ ...prev, [name]: "" }));
  };

  // ── Client-side validation ─────────────────────────────────────────────────

  const validate = () => {
    const e = {};
    const { firstName, lastName, email, username, password, confirm_password } = formData;

    if (!firstName.trim() || firstName.trim().length < 2)
      e.firstName = "First name must be at least 2 characters.";
    if (!lastName.trim() || lastName.trim().length < 2)
      e.lastName = "Last name must be at least 2 characters.";
    if (!email.trim() || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email))
      e.email = "Please enter a valid email address.";
    if (!username.trim() || username.trim().length < 6)
      e.username = "Username must be at least 6 characters.";
    if (/\s/.test(username))
      e.username = "Username must not contain spaces.";
    if (!/[A-Z]/.test(username))
      e.username = "Username must contain at least one uppercase letter.";
    if (!password || password.length < 8)
      e.password = "Password must be at least 8 characters.";
    if (!/[A-Z]/.test(password))
      e.password = "Password must contain at least one uppercase letter.";
    if (!/[a-z]/.test(password))
      e.password = "Password must contain at least one lowercase letter.";
    if (!/\d/.test(password))
      e.password = "Password must contain at least one digit.";
    if (password !== confirm_password)
      e.confirm_password = "Passwords do not match.";

    setErrors(e);
    return Object.keys(e).length === 0;
  };

  // ── Form submit → POST /auth/signup/ ──────────────────────────────────────

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!validate()) return;

    setLoading(true);

    // Build payload exactly as backend expects
    const payload = {
      username: formData.username.trim(),
      first_name: formData.firstName.trim(),
      last_name: formData.lastName.trim(),
      email: formData.email.trim().toLowerCase(),
      password: formData.password,
      confirm_password: formData.confirm_password,
    };
    if (formData.birth_date) payload.birth_date = formData.birth_date;
    if (formData.nationality_id) payload.nationality_id = formData.nationality_id;

    try {
      const res = await fetch("/auth/signup/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      const data = await res.json();

      if (!res.ok) {
        // Map DRF field errors back to local form keys
        const drfErrors = parseDRFErrors(data);
        // Remap snake_case DRF keys → our camelCase state keys
        const mapped = {};
        if (drfErrors.first_name) mapped.firstName = drfErrors.first_name;
        if (drfErrors.last_name) mapped.lastName = drfErrors.last_name;
        if (drfErrors.email) mapped.email = drfErrors.email;
        if (drfErrors.username) mapped.username = drfErrors.username;
        if (drfErrors.password) mapped.password = drfErrors.password;
        if (drfErrors.confirm_password) mapped.confirm_password = drfErrors.confirm_password;
        if (drfErrors.nationality_id) mapped.nationality_id = drfErrors.nationality_id;
        if (drfErrors.detail) mapped.detail = drfErrors.detail;
        setErrors(mapped);
        return;
      }

      // ✅ OTP sent — move to OTP stage
      setStage("otp");
    } catch {
      setErrors({ detail: "Network error. Please try again." });
    } finally {
      setLoading(false);
    }
  };

  // ── OTP verified callback ──────────────────────────────────────────────────

  const handleOtpSuccess = ({ userId, access, refresh }) => {
    localStorage.setItem("token", access);
    localStorage.setItem("refresh_token", refresh);
    localStorage.setItem("user_id", userId);
    setPendingUserId(userId);
    setStage("interests");
  };

  // ── Interests done callback ────────────────────────────────────────────────

  const handleInterestsDone = () => {
    close();
    window.location.reload();
  };

  // ── Render stages ─────────────────────────────────────────────────────────

  if (stage === "otp") {
    return (
      <OtpModal
        email={formData.email}
        close={() => setStage("form")}
        onSuccess={handleOtpSuccess}
      />
    );
  }

  if (stage === "interests") {
    return (
      <InterestsModal
        userId={pendingUserId}
        onDone={handleInterestsDone}
      />
    );
  }

  // ── Stage "form" ───────────────────────────────────────────────────────────

  const pwdStrength = passwordStrengthLabel(formData.password);

  return (
    <div className="signup-modal-container active">
      <div className="modal">
        <FaTimes className="close-icon" onClick={close} />
      </div>

      <div className="signup-wrapper">
        <div className="form_box">

          {/* ── Header ── */}
          <h2 style={{ marginBottom: "24px", color: "#1a1a1a" }}>
            Create Your Account
          </h2>

          <form onSubmit={handleSubmit} noValidate>

            {/* ── Row 1: First + Last name ── */}
            <div className="form_row">
              <div className="input_group icon_input">
                <label htmlFor="signup-first-name">First Name *</label>
                <FaUser className="input_icon" />
                <input
                  id="signup-first-name"
                  name="firstName"
                  value={formData.firstName}
                  onChange={handleChange}
                  placeholder="Ahmed"
                  autoComplete="given-name"
                />
                {errors.firstName && (
                  <p className="error">{errors.firstName}</p>
                )}
              </div>

              <div className="input_group icon_input">
                <label htmlFor="signup-last-name">Last Name *</label>
                <FaUser className="input_icon" />
                <input
                  id="signup-last-name"
                  name="lastName"
                  value={formData.lastName}
                  onChange={handleChange}
                  placeholder="Hassan"
                  autoComplete="family-name"
                />
                {errors.lastName && (
                  <p className="error">{errors.lastName}</p>
                )}
              </div>
            </div>

            {/* ── Row 2: Email + Username ── */}
            <div className="form_row">
              <div className="input_group icon_input">
                <label htmlFor="signup-email">Email Address *</label>
                <FaEnvelope className="input_icon" />
                <input
                  id="signup-email"
                  type="email"
                  name="email"
                  value={formData.email}
                  onChange={handleChange}
                  placeholder="ahmed@gmail.com"
                  autoComplete="email"
                  autoCapitalize="none"
                  autoCorrect="off"
                  spellCheck={false}
                />
                {errors.email && <p className="error">{errors.email}</p>}
              </div>

              <div className="input_group icon_input">
                <label htmlFor="signup-username">
                  Username *{" "}
                  <span style={{ fontWeight: 400, color: "#999", fontSize: "12px" }}>
                    (min 6, 1 uppercase)
                  </span>
                </label>
                <FaUser className="input_icon" />
                <input
                  id="signup-username"
                  name="username"
                  value={formData.username}
                  onChange={handleChange}
                  placeholder="AhmedH"
                  autoComplete="username"
                />
                {errors.username && (
                  <p className="error">{errors.username}</p>
                )}
              </div>
            </div>

            {/* ── Row 3: Date of Birth ── */}
            <div className="form_row">
              <div className="input_group full icon_input">
                <label htmlFor="signup-dob">
                  Date of Birth{" "}
                  {calculatedAge !== "" && (
                    <span style={{ color: "#d0872e", fontWeight: 600 }}>
                      (Age: {calculatedAge})
                    </span>
                  )}
                </label>
                <FaCalendarAlt className="input_icon" />
                <input
                  id="signup-dob"
                  type="date"
                  name="birth_date"
                  value={formData.birth_date}
                  onChange={handleChange}
                  max={new Date().toISOString().split("T")[0]}
                />
              </div>
            </div>

            {/* ── Row 4: Nationality (searchable dropdown) ── */}
            <div className="form_row">
              <div className="input_group full icon_input">
                <label htmlFor="signup-nationality">Nationality</label>
                <FaGlobe className="input_icon select_icon" />
                <Select
                  inputId="signup-nationality"
                  options={natOptions}
                  isLoading={natLoading}
                  isSearchable
                  isClearable
                  placeholder={
                    natLoading ? "Loading nationalities…" : "Search nationality…"
                  }
                  onChange={(selected) =>
                    setFormData((prev) => ({
                      ...prev,
                      nationality_id: selected ? selected.value : null,
                    }))
                  }
                  classNamePrefix="react-select"
                />
                {errors.nationality_id && (
                  <p className="error">{errors.nationality_id}</p>
                )}
              </div>
            </div>

            {/* ── Row 5: Passwords ── */}
            <div className="form_row">
              <div className="input_group icon_input password_group">
                <label htmlFor="signup-password">Password *</label>
                <FaLock className="input_icon" />
                <input
                  id="signup-password"
                  type={showPassword ? "text" : "password"}
                  name="password"
                  value={formData.password}
                  onChange={handleChange}
                  placeholder="Secret@123"
                  autoComplete="new-password"
                />
                <span
                  className="show_hide"
                  onClick={() => setShowPassword((v) => !v)}
                  aria-label="Toggle password visibility"
                >
                  {showPassword ? <FaEyeSlash /> : <FaEye />}
                </span>
                {errors.password && (
                  <p className="error">{errors.password}</p>
                )}
                {formData.password && !errors.password && (
                  <p
                    className={`password_strength ${pwdStrength.toLowerCase()}`}
                  >
                    {pwdStrength}
                  </p>
                )}
              </div>

              <div className="input_group icon_input password_group">
                <label htmlFor="signup-confirm-password">
                  Confirm Password *
                </label>
                <FaLock className="input_icon" />
                <input
                  id="signup-confirm-password"
                  type={showRepeat ? "text" : "password"}
                  name="confirm_password"
                  value={formData.confirm_password}
                  onChange={handleChange}
                  placeholder="Repeat password"
                  autoComplete="new-password"
                />
                <span
                  className="show_hide"
                  onClick={() => setShowRepeat((v) => !v)}
                  aria-label="Toggle repeat password visibility"
                >
                  {showRepeat ? <FaEyeSlash /> : <FaEye />}
                </span>
                {errors.confirm_password && (
                  <p className="error">{errors.confirm_password}</p>
                )}
              </div>
            </div>

            {/* ── Generic / server-level error ── */}
            {errors.detail && (
              <p
                style={{
                  color: "#e74c3c",
                  fontSize: "14px",
                  marginBottom: "12px",
                }}
              >
                {errors.detail}
              </p>
            )}

            {/* ── Submit button ── */}
            <button
              id="signup-submit-btn"
              type="submit"
              className="next_btn"
              disabled={loading}
              style={{ width: "100%", marginTop: "8px" }}
            >
              {loading ? "Sending verification code…" : "Create Account →"}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}