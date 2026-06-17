import { useState, useEffect } from "react";

/**
 * InterestsModal
 *
 * Step 3 of the registration flow.
 * Fetches categories from GET /auth/categories/
 * Posts selected IDs to POST /auth/interests/
 *
 * Props:
 *   userId  — integer returned by /auth/verify-otp/
 *   onDone() — called when interests are successfully saved
 */
function InterestsModal({ userId, onDone }) {
  const [categories, setCategories] = useState([]);  // [{ CategoryID, Name }]
  const [selected, setSelected]     = useState([]);  // selected CategoryID[]
  const [loading, setLoading]       = useState(false);
  const [fetchError, setFetchError] = useState("");
  const [submitError, setSubmitError] = useState("");

  // ── Fetch categories on mount ──────────────────────────────────────────────
  useEffect(() => {
    const fetchCategories = async () => {
      try {
        const res = await fetch("/auth/categories/");
        if (!res.ok) throw new Error("Failed to load categories.");
        const data = await res.json();
        setCategories(data);
      } catch (err) {
        setFetchError(err.message || "Could not load categories.");
      }
    };
    fetchCategories();
  }, []);

  // ── Toggle selection ───────────────────────────────────────────────────────
  const toggle = (id) => {
    setSelected((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]
    );
    setSubmitError("");
  };

  // ── Submit interests ───────────────────────────────────────────────────────
  const handleSubmit = async () => {
    if (selected.length < 3) {
      setSubmitError("Please select at least 3 interests.");
      return;
    }

    setLoading(true);
    setSubmitError("");

    try {
      const res = await fetch("/auth/interests/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          user_id:      userId,
          category_ids: selected,
        }),
      });

      const data = await res.json();

      if (!res.ok) {
        const msg =
          data.category_ids?.[0] ||
          data.detail ||
          "Could not save interests.";
        setSubmitError(msg);
        return;
      }

      // ✅ Interests saved
      onDone();
    } catch {
      setSubmitError("Network error. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  // ── Render ─────────────────────────────────────────────────────────────────

  return (
    <div
      style={{
        position: "fixed",
        inset: 0,
        background: "rgba(0,0,0,0.55)",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        zIndex: 2000,
      }}
    >
      <div
        style={{
          background: "#fff",
          borderRadius: "18px",
          padding: "40px",
          width: "min(500px, 92vw)",
          boxShadow: "0 20px 60px rgba(0,0,0,0.15)",
          animation: "fadeIn 0.3s ease",
        }}
      >
        <h2 style={{ marginBottom: "6px", color: "#1a1a1a" }}>
          Your Travel Interests
        </h2>
        <p style={{ color: "#666", fontSize: "14px", marginBottom: "20px" }}>
          Choose at least <strong>3</strong> to personalise your experience.
        </p>

        {fetchError && (
          <p style={{ color: "#e74c3c", marginBottom: "16px" }}>{fetchError}</p>
        )}

        {/* Category grid */}
        <div
          id="interests-grid"
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fill, minmax(140px, 1fr))",
            gap: "12px",
            marginBottom: "24px",
          }}
        >
          {categories.map(({ CategoryID, Name }) => {
            const isSelected = selected.includes(CategoryID);
            return (
              <button
                key={CategoryID}
                id={`interest-${CategoryID}`}
                type="button"
                onClick={() => toggle(CategoryID)}
                style={{
                  padding: "12px 10px",
                  borderRadius: "10px",
                  border: isSelected
                    ? "2px solid #d0872e"
                    : "2px solid #e0e0e0",
                  background: isSelected ? "#d0872e" : "#fafafa",
                  color: isSelected ? "#fff" : "#333",
                  cursor: "pointer",
                  fontWeight: 500,
                  fontSize: "14px",
                  transition: "all 0.2s ease",
                }}
              >
                {Name}
              </button>
            );
          })}
        </div>

        {/* Selection count */}
        <p style={{ fontSize: "13px", color: "#888", marginBottom: "12px" }}>
          {selected.length} selected{selected.length < 3 ? ` (need ${3 - selected.length} more)` : " ✓"}
        </p>

        {submitError && (
          <p
            style={{
              color: "#e74c3c",
              fontSize: "14px",
              marginBottom: "12px",
            }}
          >
            {submitError}
          </p>
        )}

        <button
          id="interests-submit-btn"
          onClick={handleSubmit}
          disabled={loading || selected.length < 3}
          style={{
            width: "100%",
            padding: "13px",
            background:
              selected.length >= 3 ? "#d0872e" : "#ccc",
            color: "#fff",
            border: "none",
            borderRadius: "8px",
            fontSize: "15px",
            fontWeight: 600,
            cursor: selected.length >= 3 ? "pointer" : "not-allowed",
            transition: "background 0.2s",
          }}
        >
          {loading ? "Saving…" : "Finish — Welcome to Kemet! 🎉"}
        </button>
      </div>
    </div>
  );
}

export default InterestsModal;
