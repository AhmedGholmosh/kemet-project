import React, { useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";

export default function JourneyPage() {
  const location = useLocation();
  const navigate = useNavigate();
  const itinerary = location.state?.itinerary;

  const [activeDay, setActiveDay] = useState(1);

  /* ── Guard: no data ──────────────────────────────────────────── */
  if (!itinerary) {
    return (
      <div className="page" style={{ display: "flex", alignItems: "center", justifyContent: "center" }}>
        <div style={{ position: "relative", zIndex: 2, textAlign: "center" }}>
          <h2 style={{ color: "#c9a227", fontFamily: "Playfair Display" }}>No journey data found</h2>
          <p style={{ color: "#666", marginTop: 8 }}>
            Please plan a journey first to view your itinerary.
          </p>
          <button
            className="btn"
            style={{ marginTop: 20 }}
            onClick={() => navigate("/")}
          >
            ← Back to Planner
          </button>
        </div>

        <style>{`
          .page {
            min-height: 100vh;
            padding: 60px;
            font-family: Inter;
            position: relative;
            background: url("../assets/5.jpg") center/cover no-repeat;
          }
          .page::before {
            content: "";
            position: absolute;
            inset: 0;
            background: rgba(255,255,255,0.75);
            backdrop-filter: blur(4px);
          }
          .btn {
            padding: 10px 16px;
            border: 1px solid #c9a227;
            background: white;
            color: #c9a227;
            border-radius: 10px;
            cursor: pointer;
            transition: 0.3s;
          }
          .btn:hover {
            background: #c9a227;
            color: white;
          }
        `}</style>
      </div>
    );
  }

  /* ── Derived data ────────────────────────────────────────────── */
  const { summary, days, warnings, fallback_trace } = itinerary;

  const currentDay = days.find((d) => d.day_number === activeDay) || days[0];

  // Build a readable date range for the header badge
  const formatBadgeDate = (iso) => {
    if (!iso) return "";
    const d = new Date(iso + "T00:00:00");
    return d.toLocaleDateString("en-US", { month: "short", day: "numeric" }).toUpperCase();
  };

  const firstDate = days.length > 0 ? days[0].date : "";
  const lastDate = days.length > 0 ? days[days.length - 1].date : "";
  const dateRangeLabel = `${formatBadgeDate(firstDate)} - ${formatBadgeDate(lastDate)}`;

  // Format visit_start from "HH:MM:SS" or "HH:MM" to a display-friendly "HH:MM"
  const formatTime = (t) => {
    if (!t) return "--:--";
    return t.slice(0, 5); // "09:00:00" → "09:00"
  };

  // Format day sidebar date
  const formatDayDate = (iso) => {
    if (!iso) return "";
    const d = new Date(iso + "T00:00:00");
    return d.toLocaleDateString("en-US", { month: "short", day: "numeric" }).toUpperCase();
  };

  return (
    <div className="page">

      <div className="header">

        <div className="centerBadge">
          {dateRangeLabel}
        </div>

        <h1>Your AI Journey</h1>

        <div className="desc">
          {summary.total_days} day{summary.total_days !== 1 ? "s" : ""} · {summary.total_places} place{summary.total_places !== 1 ? "s" : ""} · Total tickets: {parseFloat(summary.total_ticket_cost_egp).toLocaleString()} EGP
        </div>

        {summary.has_shortage && (
          <div className="shortage-badge">
            ⚠ Some days have fewer places than requested
          </div>
        )}
      </div>

      <div className="layout">

        {/* ── Sidebar: Day tabs ─────────────────────────────── */}
        <div className="sidebar">
          {days.map((day) => (
            <div
              key={day.day_number}
              className={`day ${activeDay === day.day_number ? "active" : ""}`}
              onClick={() => setActiveDay(day.day_number)}
            >
              <span>Day {day.day_number}</span>
              <small>{formatDayDate(day.date)}</small>
            </div>
          ))}

          <button className="clear" onClick={() => navigate("/")}>
            ← New Journey
          </button>

          {/* Fallback trace info */}
          {fallback_trace && fallback_trace.length > 0 && (
            <div className="fallback-info">
              <small style={{ color: "#888", display: "block", marginTop: 16 }}>
                📍 Expanded to nearby governorates:
              </small>
              {fallback_trace.map((fb, i) => (
                <small key={i} style={{ color: "#666", display: "block", marginLeft: 8 }}>
                  {fb.governorate_name} ({fb.distance_km.toFixed(0)} km, {fb.places_contributed} place{fb.places_contributed !== 1 ? "s" : ""})
                </small>
              ))}
            </div>
          )}
        </div>

        {/* ── Timeline: Places for active day ──────────────── */}
        <div className="timeline">
          {currentDay.places.length === 0 ? (
            <div className="empty-day">
              <p style={{ color: "#999", fontStyle: "italic" }}>
                No places scheduled for this day.
              </p>
            </div>
          ) : (
            currentDay.places.map((place, i) => (
              <div key={place.place_id || i} className="item">

                <div className="time">{formatTime(place.visit_start)}</div>

                <div className="line">
                  <div className="dot"></div>
                </div>

                <div className="card">

                  <div
                    className="img"
                    style={{
                      backgroundImage: place.image_url ? `url(${place.image_url})` : 'none',
                      backgroundSize: 'cover',
                      backgroundPosition: 'center',
                    }}
                  />

                  <div className="info">
                    <h3>{place.name}</h3>
                    <p>{place.reason_summary}</p>

                    <div className="tags">
                      <span>{place.duration_hours} HR{place.duration_hours !== 1 ? "S" : ""}</span>
                      <span>{parseFloat(place.ticket_price_egp).toLocaleString()} EGP</span>
                      {place.governorate_name && (
                        <span>{place.governorate_name}</span>
                      )}
                    </div>
                  </div>

                  <button
                    className="btn"
                    onClick={() => navigate(`/details/${place.place_id}`)}
                  >
                    Details
                  </button>

                </div>
              </div>
            ))
          )}

          {/* Warnings for current day */}
          {warnings &&
            warnings
              .filter((w) => w.day_number === activeDay)
              .map((w, i) => (
                <div key={i} className="warning-card">
                  {w.type === "shortage"
                    ? `⚠ ${w.deficit} fewer place${w.deficit !== 1 ? "s" : ""} than requested`
                    : `⏰ Hours conflict at ${w.place_name}`}
                </div>
              ))}
        </div>

      </div>

      {/* STYLE */}
      <style>{`

        /* 🌤 BACKGROUND IMAGE (CSS ONLY) */
        .page {
          min-height: 100vh;
          padding: 60px;
          font-family: Inter;
          position: relative;
          background: url("../assets/5.jpg")
            center/cover no-repeat;
        }

        /* LIGHT OVERLAY */
        .page::before {
          content: "";
          position: absolute;
          inset: 0;
          background: rgba(255,255,255,0.75);
          backdrop-filter: blur(4px);
        }

        .header, .layout {
          position: relative;
          z-index: 2;
          justify-content:center;
        }
          .header{
  text-align:center;
}

.centerBadge{
  display:inline-block;
  padding:6px 14px;
  border-radius:20px;
  border:1px solid #c9a22755;
  color:#c9a227;
  background:white;
  font-size:12px;
  margin-bottom:10px;
}

        /* HEADER */
        .header h1 {
          font-size: 56px;
          color: #c9a227;
          font-family: "Playfair Display";
          margin: 10px 0;
        }

        .badge {
          padding: 6px 14px;
          border-radius: 20px;
          border: 1px solid #c9a22755;
          color: #c9a227;
          background: white;
        }

        .meta {
          display: flex;
          gap: 20px;
          color: #555;
        }

        .shortage-badge {
          display: inline-block;
          margin-top: 10px;
          padding: 6px 16px;
          border-radius: 20px;
          background: #fff3cd;
          color: #856404;
          font-size: 13px;
          border: 1px solid #ffc107;
        }

        /* LAYOUT */
        .layout {
          display: flex;
          gap: 60px;
          margin-top: 40px;
        }

        /* SIDEBAR */
        .sidebar {
          width: 220px;
        }
.desc {

  color: #555;
  font-size: 16px;
  font-weigh:100;
  line-height: 1.6;
  margin-top: 10px;
}
        .day {
          padding: 12px;
          display: flex;
          justify-content: space-between;
          cursor: pointer;
          color: #666;
          border-left: 2px solid transparent;
          transition: 0.3s;
          background: white;
          margin-bottom: 10px;
          border-radius: 10px;
          box-shadow: 0 4px 10px rgba(0,0,0,0.05);
        }

        .day.active {
          border-left: 3px solid #c9a227;
          color: black;
        }

        .clear {
          margin-top: 20px;
          width: 100%;
          padding: 10px;
          border: 1px solid #c9a227;
          background: white;
          color: #c9a227;
          cursor: pointer;
          border-radius: 10px;
        }

        /* TIMELINE */
        .timeline {
          flex: 1;
        }

        .item {
          display: flex;
          margin-bottom: 45px;
        }

        .time {
          width: 80px;
          color: #666;
        }

        .line {
          width: 40px;
          position: relative;
        }

        .line::before {
          content: "";
          position: absolute;
          width: 1px;
          height: 100%;
          background: #ddd;
          left: 50%;
        }

        .dot {
          width: 10px;
          height: 10px;
          background: #c9a227;
          border-radius: 50%;
          position: absolute;
          left: 50%;
          transform: translateX(-50%);
          top: 5px;
        }

        /* CARD */
        .card {
          display: flex;
          align-items: center;
          gap: 20px;
          background: white;
          padding: 18px;
          border-radius: 14px;
          width: 100%;
          box-shadow: 0 10px 25px rgba(0,0,0,0.08);
        }

        .img {
          width: 130px;
          height: 95px;
          background: #eee;
          border-radius: 12px;
        }

        .info h3 {
          margin: 0;
          color: #c9a227;
        }

        .info p {
          color: #666;
          font-size: 13px;
        }

        .tags {
          display: flex;
          gap: 10px;
          margin-top: 8px;
        }

        .tags span {
          background: #f5f5f5;
          padding: 4px 10px;
          border-radius: 20px;
          font-size: 11px;
        }

        .btn {
          margin-left: auto;
          padding: 10px 16px;
          border: 1px solid #c9a227;
          background: white;
          color: #c9a227;
          border-radius: 10px;
          cursor: pointer;
          transition: 0.3s;
        }

        .btn:hover {
          background: #c9a227;
          color: white;
        }

        .warning-card {
          margin-top: 8px;
          padding: 10px 16px;
          border-radius: 10px;
          background: #fff3cd;
          color: #856404;
          font-size: 13px;
          border: 1px solid #ffc10744;
        }

        .empty-day {
          padding: 40px;
          text-align: center;
        }

        /* RESPONSIVE */
        @media (max-width: 768px) {
          .layout {
            flex-direction: column;
          }

          .item {
            flex-direction: column;
          }

          .line {
            display: none;
          }

          .btn {
            margin-left: 0;
            margin-top: 10px;
          }
        }
      `}</style>
    </div>
  );
}