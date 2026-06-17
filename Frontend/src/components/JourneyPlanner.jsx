import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import "./JourneyPlanner.css";

const API_BASE = "http://127.0.0.1:8003/api/v1";

export default function JourneyExact() {
  const navigate = useNavigate();

  /* ── Fetched lookup data ─────────────────────────────────────── */
  const [governorates, setGovernorates] = useState([]);
  const [categories, setCategories] = useState([]);

  /* ── Form state ──────────────────────────────────────────────── */
  const [selectedGovId, setSelectedGovId] = useState("");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [budget, setBudget] = useState(5000);
  const [selectedCategoryIds, setSelectedCategoryIds] = useState([]);
  const [placesPerDay, setPlacesPerDay] = useState(3);

  /* ── UI state ────────────────────────────────────────────────── */
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");

  /* ── Fetch governorates & categories on mount ────────────────── */
  useEffect(() => {
    async function fetchLookups() {
      try {
        const [govRes, catRes] = await Promise.all([
          fetch(`${API_BASE}/governorates/`),
          fetch(`${API_BASE}/categories/`),
        ]);
        const govData = await govRes.json();
        const catData = await catRes.json();
        setGovernorates(govData.governorates || []);
        setCategories(catData.categories || []);
      } catch (err) {
        console.error("Failed to load lookup data:", err);
        setError("Could not connect to the server. Please try again later.");
      }
    }
    fetchLookups();
  }, []);

  /* ── Toggle an interest category (unlimited) ────────────────── */
  const toggleCategory = (id) => {
    setSelectedCategoryIds((prev) =>
      prev.includes(id) ? prev.filter((c) => c !== id) : [...prev, id]
    );
  };

  /* ── Submit handler ──────────────────────────────────────────── */
  const handleSubmit = async () => {
    // 1️⃣ Clear any previous error at the very start
    setError("");

    // 2️⃣ Frontend validation — catch ALL missing fields before hitting the API
    if (!selectedGovId || !startDate || !endDate || selectedCategoryIds.length === 0) {
      setError("Please select a governorate, date range, and at least one interest.");
      return;
    }
    if (startDate > endDate) {
      setError("Start date must be before end date.");
      return;
    }
    // Backend enforces a maximum of 7 days — mirror it here to fail fast
    const daysDiff =
      (new Date(endDate) - new Date(startDate)) / (1000 * 60 * 60 * 24) + 1;
    if (daysDiff > 7) {
      setError("Journey duration cannot exceed 7 days. Please adjust your dates.");
      return;
    }

    setIsLoading(true);

    try {
      const payload = {
        governorate_id: parseInt(selectedGovId, 10),
        start_date: startDate,
        end_date: endDate,
        budget_journey: parseFloat(budget),
        interest_category_ids: selectedCategoryIds,
        places_per_day: parseInt(placesPerDay, 10),
      };

      const res = await fetch(`${API_BASE}/journey/assemble/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      // 3️⃣ Check HTTP status BEFORE parsing the body.
      //    Early return here keeps the catch block reserved for true network failures only.
      if (!res.ok) {
        const errorData = await res.json();

        // The backend sends: { "error": "<summary>", "details": { field: ["msg"] } }
        // We surface the summary first, then append each field-level detail.
        let msg = "Something went wrong. Please try again.";

        if (typeof errorData === "object" && errorData !== null) {
          // Top-level summary (e.g. "Journey request validation failed")
          msg = errorData.error || errorData.detail || msg;

          // Append field-level details from errorData.details (DRF / custom validators)
          const details = errorData.details;
          if (details && typeof details === "object") {
            const fieldMessages = Object.entries(details)
              .map(([field, messages]) =>
                Array.isArray(messages)
                  ? `${field}: ${messages.join(" ")}`
                  : `${field}: ${messages}`
              )
              .join("  |  ");
            if (fieldMessages) msg = `${msg} — ${fieldMessages}`;
          }
        } else {
          msg = String(errorData);
        }

        setError(msg);
        return; // ← early return: no throw, catch block is never reached
      }

      const data = await res.json();
      navigate("/journey-result", { state: { itinerary: data } });
    } catch (err) {
      // Only reached on a genuine network failure (fetch() throws "Failed to fetch").
      // Backend HTTP errors are handled above and never reach here.
      console.error("Journey assembly failed:", err);
      setError(
        err.message === "Failed to fetch"
          ? "Network error — is the backend running on port 8003?"
          : err.message || "An unexpected error occurred."
      );
    } finally {
      setIsLoading(false);
    }
  };

  /* ── Render ──────────────────────────────────────────────────── */
  return (
    <div className="journey-wrapper">
      <div className="bg-overlay"></div>

      <div className="journey-card">
        <h1>Plan Your Journey</h1>
        <p>
          Design your expedition through the sands of time. Select your
          preferences to uncover a tailored experience.
        </p>



        <div className="form-grid">
          {/* ── Governorate ─────────────────────────────── */}
          <div className="field">
            <label>GOVERNORATE</label>
            <select
              value={selectedGovId}
              onChange={(e) => setSelectedGovId(e.target.value)}
            >
              <option value="">Select Region</option>
              {governorates.map((gov) => (
                <option key={gov.governorate_id} value={gov.governorate_id}>
                  {gov.name}
                </option>
              ))}
            </select>
          </div>

          {/* ── Budget ──────────────────────────────────── */}
          <div className="field">
            <label>BUDGET</label>
            <input
              type="range"
              min="100"
              max="20000"
              step="100"
              value={budget}
              onChange={(e) => setBudget(e.target.value)}
            />
            <div className="budget">{Number(budget).toLocaleString()} EGP</div>
          </div>

          {/* ── Date Range ──────────────────────────────── */}
          <div className="field">
            <label>DATE RANGE</label>
            <div className="date-box">
              <input
                type="date"
                value={startDate}
                onChange={(e) => setStartDate(e.target.value)}
              />
              <span>to</span>
              <input
                type="date"
                value={endDate}
                onChange={(e) => setEndDate(e.target.value)}
              />
            </div>
          </div>

          {/* ── Places Per Day (dynamic) ─────────────────── */}
          <div className="field">
            <label>PLACES PER DAY</label>
            <select
              className="ppd-badge"
              value={placesPerDay}
              onChange={(e) => setPlacesPerDay(e.target.value)}
            >
              {[1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map((n) => (
                <option key={n} value={n}>
                  {n} place{n !== 1 ? "s" : ""} / day
                </option>
              ))}
            </select>
          </div>
        </div>

        {/* ── Interest Categories (replaces company-row) ── */}
        <div className="interests-section">
          <label className="interests-label">
            INTERESTS <span className="interests-hint">(select your preferences)</span>
          </label>
          <div className="company-row">
            {categories.map((cat) => (
              <div
                key={cat.category_id}
                className={`company-card ${
                  selectedCategoryIds.includes(cat.category_id) ? "active" : ""
                }`}
                onClick={() => toggleCategory(cat.category_id)}
              >
                {cat.name}
              </div>
            ))}
          </div>
        </div>

        {/* ── Validation / backend error banner ────────────────── */}
        {error && (
          <div
            style={{
              color: "#d9534f",
              backgroundColor: "#f2dede",
              padding: "10px",
              borderRadius: "5px",
              marginBottom: "15px",
              textAlign: "center",
              fontSize: "14px",
            }}
          >
            {error}
          </div>
        )}

        <button
          className="main-btn"
          onClick={handleSubmit}
          disabled={isLoading}
        >
          {isLoading ? "Assembling your journey…" : "Plan My Journey →"}
        </button>
      </div>
    </div>
  );
}