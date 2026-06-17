import React, { useEffect, useState } from "react";
import { useParams, useNavigate, useSearchParams } from "react-router-dom";
import { FaHeart, FaBookmark, FaMapMarkerAlt, FaCalendarAlt, FaClock } from "react-icons/fa";
import Navbar from "../components/Navbar";
import Footer from "../components/Footer";
import djangoApi from "../services/djangoApi";
import "./museumDetails.css";

function Details() {
  const { id } = useParams();
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();

  // ── Detect item type from URL query or fallback to "place" ──
  const [itemType, setItemType] = useState(searchParams.get("type") || "place");

  // ── The base API path changes based on item type ──
  const basePath = itemType === "event" ? "/events" : "/places";

  // ── Core state ─────────────────────────────────────────
  const [detail, setDetail] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // ── Interaction state ──────────────────────────────────
  const [rating, setRating] = useState(0);
  const [hover, setHover] = useState(null);
  const [message, setMessage] = useState("");
  const [averageRating, setAverageRating] = useState(0);
  const [reviewsCount, setReviewsCount] = useState(0);
  const [isFavourited, setIsFavourited] = useState(false);
  const [isWishlisted, setIsWishlisted] = useState(false);

  // ── Booking modal ──────────────────────────────────────
  const [showBooking, setShowBooking] = useState(false);
  const [bookingDate, setBookingDate] = useState("");
  const [guests, setGuests] = useState(1);

  const token = localStorage.getItem("token");

  // ── Helper to populate state from API response ─────────
  const populateState = (data) => {
    setDetail(data);
    setAverageRating(parseFloat(data.average_rating) || 0);
    setReviewsCount(data.total_reviews || 0);
    setIsFavourited(data.user_has_favourited || false);
    setIsWishlisted(data.user_has_wishlisted || false);
    setRating(data.user_rating || 0);
  };

  // ── Fetch details on mount / id change ─────────────────
  useEffect(() => {
    const fetchDetail = async () => {
      setLoading(true);
      setError(null);

      // Read type hint from URL query param
      const typeHint = searchParams.get("type");

      const logHistory = (placeId) => {
        if (token) {
          fetch("/profile/history/", {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
              Authorization: `Bearer ${token.replace(/"/g, "")}`,
            },
            body: JSON.stringify({ place_id: placeId }),
          }).catch((err) => console.error("History logging failed:", err));
        }
      };

      // Strategy: if type hint exists, use it directly.
      // Otherwise try /places/ first, then fallback to /events/
      if (typeHint === "event") {
        setItemType("event");
        try {
          const res = await djangoApi.get(`/events/${id}/`);
          populateState(res.data);
        } catch (err) {
          console.error("Error fetching event:", err);
          setError("Failed to load event details.");
        } finally {
          setLoading(false);
        }
      } else if (typeHint === "place") {
        setItemType("place");
        try {
          const res = await djangoApi.get(`/places/${id}/`);
          populateState(res.data);
          logHistory(id);
        } catch (err) {
          console.error("Error fetching place:", err);
          setError("Failed to load place details.");
        } finally {
          setLoading(false);
        }
      } else {
        // No type hint — try places first, fallback to events
        try {
          const res = await djangoApi.get(`/places/${id}/`);
          setItemType("place");
          populateState(res.data);
          logHistory(id);
          setLoading(false);
        } catch {
          try {
            const res = await djangoApi.get(`/events/${id}/`);
            setItemType("event");
            populateState(res.data);
          } catch (err) {
            console.error("Error fetching details:", err);
            setError("Item not found.");
          } finally {
            setLoading(false);
          }
        }
      }
    };

    fetchDetail();
    window.scrollTo(0, 0);
  }, [id, searchParams]);

  // ── POST /{basePath}/{id}/rate/ ────────────────────────
  const handleRate = async (star) => {
    setRating(star);
    if (!token) { alert("Please login to rate."); return; }
    try {
      const res = await djangoApi.post(`${basePath}/${id}/rate/`, { rating: star });
      setAverageRating(parseFloat(res.data.average_rating) || averageRating);
      setReviewsCount(res.data.total_reviews ?? reviewsCount);
    } catch (err) {
      console.error("Rating error:", err);
    }
  };

  // ── POST /{basePath}/{id}/favourite/ ───────────────────
  const handleFavourite = async () => {
    if (!token) { alert("Login to add to favourites."); return; }
    try {
      const res = await djangoApi.post(`${basePath}/${id}/favourite/`);
      setIsFavourited(res.data.favourited);
    } catch (err) {
      console.error("Favourite error:", err);
    }
  };

  // ── POST /{basePath}/{id}/wishlist/ ────────────────────
  const handleWishlist = async () => {
    if (!token) { alert("Login to add to wishlist."); return; }
    try {
      const res = await djangoApi.post(`${basePath}/${id}/wishlist/`);
      setIsWishlisted(res.data.wishlisted);
    } catch (err) {
      console.error("Wishlist error:", err);
    }
  };

  // ── Google Maps redirect ───────────────────────────────
  const openGoogleMaps = () => {
    if (detail?.location?.latitude && detail?.location?.longitude) {
      window.open(
        `https://www.google.com/maps/search/?api=1&query=${detail.location.latitude},${detail.location.longitude}`,
        '_blank'
      );
    } else if (detail?.location?.map_link) {
      window.open(detail.location.map_link, '_blank');
    }
  };

  // ── Booking handler ────────────────────────────────────
  const handleBooking = () => {
    if (!token) { alert("Please login first."); return; }
    if (!bookingDate) { alert("Please select a date."); return; }
    alert(`Booking confirmed for ${bookingDate} with ${guests} guest(s) 🎉`);
    setShowBooking(false);
  };

  // ── Loading skeleton ───────────────────────────────────
  if (loading) {
    return (
      <>
        <Navbar />
        <div className="skeleton-container">
          <div className="skeleton-hero"></div>
          <div className="skeleton-text"></div>
          <div className="skeleton-grid"></div>
        </div>
      </>
    );
  }

  // ── Error state ────────────────────────────────────────
  if (error || !detail) {
    return (
      <>
        <Navbar />
        <div className="museum-page" style={{ textAlign: 'center', padding: '100px 20px' }}>
          <h2>{error || "Not found."}</h2>
          <button className="museum-primary-btn" onClick={() => navigate('/')} style={{ marginTop: '20px' }}>
            Go Home
          </button>
        </div>
        <Footer />
      </>
    );
  }

  // ── Derive display values ──────────────────────────────
  const isEvent = itemType === "event";
  const heroImage = detail.photos?.[0] || "https://images.unsplash.com/photo-1587974928442-77dc3e0dba72";
  const galleryImages = detail.photos || [];
  const tickets = (detail.tickets || []).filter(t => t.ticket_category); // omit ticket_type

  // Related items — places have related_places, events have related_events
  const relatedItems = isEvent ? (detail.related_events || []) : (detail.related_places || []);
  const relatedIdKey = isEvent ? "event_id" : "place_id";
  const relatedLabel = isEvent ? "Related Events" : "Related Places";

  return (
    <>
      <Navbar />

      <div className="museum-page">
        <div className="museum-container">
          {/* ═══════════ LEFT COLUMN ═══════════ */}
          <div className="museum-left">

            {/* ── Hero Section ── */}
            <div className="museum-hero">
              <div className="museum-hero-text">
                <h1>{detail.name}</h1>

                {/* Event-specific: type badge */}
                {isEvent && detail.event_type && (
                  <span style={{
                    background: 'rgba(208, 135, 46, 0.15)', color: '#c97f1a',
                    padding: '4px 12px', borderRadius: '20px', fontSize: '12px',
                    fontWeight: 600, display: 'inline-block', marginBottom: '10px'
                  }}>
                    {detail.event_type}
                  </span>
                )}

                <div className="museum-rating">
                  {"★".repeat(Math.round(averageRating))}
                  {"☆".repeat(5 - Math.round(averageRating))}
                  <span> {averageRating.toFixed(1)} ({reviewsCount} Reviews)</span>
                </div>

                {/* Event-specific: date & time */}
                {isEvent && (detail.start_date || detail.start_time) && (
                  <div style={{ display: 'flex', gap: '16px', marginBottom: '12px', fontSize: '14px', color: '#555' }}>
                    {detail.start_date && (
                      <span><FaCalendarAlt style={{ marginRight: '5px', color: '#c97f1a' }} />{detail.start_date}</span>
                    )}
                    {detail.start_time && (
                      <span><FaClock style={{ marginRight: '5px', color: '#c97f1a' }} />{detail.start_time}</span>
                    )}
                  </div>
                )}

                <p>{detail.short_description || detail.description}</p>

                <div style={{ marginTop: "15px" }}>
                  <button className="museum-primary-btn" onClick={() => setShowBooking(true)}>
                    PLAN YOUR JOURNEY
                  </button>

                  <button
                    className={`wishlist-btn ${isFavourited ? "active" : ""}`}
                    onClick={handleFavourite}
                    title={isFavourited ? "Remove from Favourites" : "Add to Favourites"}
                  >
                    <FaHeart />
                  </button>

                  <button
                    className={`wishlist-btn ${isWishlisted ? "active" : ""}`}
                    onClick={handleWishlist}
                    title={isWishlisted ? "Remove from Wishlist" : "Add to Wishlist"}
                    style={{ borderColor: isWishlisted ? '#c97f1a' : undefined, color: isWishlisted ? '#c97f1a' : undefined }}
                  >
                    <FaBookmark />
                  </button>
                </div>
              </div>

              <div className="museum-hero-img">
                <img
                  src={heroImage}
                  alt={detail.name}
                  loading="lazy"
                  onError={(e) => (e.target.src = "https://via.placeholder.com/600x400")}
                />
              </div>
            </div>

            {/* ── About Section ── */}
            {detail.description && (
              <div className="museum-about">
                <h2>About</h2>
                <p>{detail.description}</p>
              </div>
            )}

            {/* ── Gallery Section ── */}
            {galleryImages.length > 0 && (
              <div className="museum-gallery">
                <h2>Gallery</h2>
                <div className="museum-gallery-grid">
                  {galleryImages.map((img, i) => (
                    <img
                      key={i}
                      src={img}
                      alt={`Gallery ${i + 1}`}
                      loading="lazy"
                      onError={(e) => (e.target.src = "https://via.placeholder.com/400x300")}
                    />
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* ═══════════ RIGHT COLUMN ═══════════ */}
          <div className="museum-right">
            <div className="museum-info-card">
              <h3>Key Information</h3>

              {/* Place-specific: opening hours */}
              {!isEvent && detail.opening_hours && (
                <p><strong>Hours:</strong> {detail.opening_hours}</p>
              )}

              {/* Event-specific: date & time in sidebar */}
              {isEvent && detail.start_date && (
                <p><strong>Date:</strong> {detail.start_date}</p>
              )}
              {isEvent && detail.start_time && (
                <p><strong>Time:</strong> {detail.start_time}</p>
              )}

              {/* Tickets — rendered without ticket_type per requirement */}
              {tickets.length > 0 && (
                <div style={{ marginTop: '10px' }}>
                  <strong>Pricing:</strong>
                  {tickets.map((t, i) => (
                    <p key={i} style={{ marginLeft: '10px', fontSize: '14px', color: '#555' }}>
                      {t.ticket_category}: {t.price} {t.currency}
                    </p>
                  ))}
                </div>
              )}

              {/* Location — only address, NO area/governorate */}
              {detail.location && (
                <p style={{ marginTop: '10px' }}>
                  <strong>Location:</strong> {detail.location.address}
                </p>
              )}

              {/* ── Interactive Google Maps ── */}
              {detail.location && (detail.location.latitude || detail.location.map_link) && (
                <button
                  className="museum-map-btn"
                  onClick={openGoogleMaps}
                  style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '8px' }}
                >
                  <FaMapMarkerAlt /> Open in Google Maps
                </button>
              )}
            </div>

            {/* ── Related Items (Places or Events) ── */}
            {relatedItems.length > 0 && (
              <div className="museum-related">
                <h3>{relatedLabel}</h3>
                {relatedItems.map((item) => (
                  <div
                    key={item[relatedIdKey]}
                    className="museum-related-card"
                    onClick={() => navigate(`/details/${item[relatedIdKey]}?type=${itemType}`)}
                    style={{ cursor: "pointer" }}
                  >
                    <img
                      src={item.photo || "https://via.placeholder.com/300x200"}
                      alt={item.name}
                      loading="lazy"
                      onError={(e) => (e.target.src = "https://via.placeholder.com/300x200")}
                    />
                    <p>{item.name}</p>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* ═══════════ BOOKING MODAL ═══════════ */}
      {showBooking && (
        <div className="booking-overlay">
          <div className="booking-modal">
            <h2>Book Your Trip</h2>
            <input type="date" value={bookingDate} onChange={(e) => setBookingDate(e.target.value)} />
            <input type="number" min="1" value={guests} onChange={(e) => setGuests(e.target.value)} />
            <button className="confirm-booking" onClick={handleBooking}>Confirm Booking</button>
            <button className="cancel-booking" onClick={() => setShowBooking(false)}>Cancel</button>
          </div>
        </div>
      )}

      {/* ═══════════ FEEDBACK / RATING SECTION ═══════════ */}
      <div className="feedback-wrapper">
        <div className="feedback-card">
          <div className="feedback-icon">💬</div>
          <h2>Submit Your Feedback</h2>

          <div className="feedback-stars">
            {[1, 2, 3, 4, 5].map((star) => (
              <span
                key={star}
                className={`star ${star <= (hover || rating) ? "active" : ""}`}
                onClick={() => handleRate(star)}
                onMouseEnter={() => setHover(star)}
                onMouseLeave={() => setHover(null)}
              >
                ★
              </span>
            ))}
          </div>

          <textarea
            placeholder="Your Message..."
            value={message}
            onChange={(e) => setMessage(e.target.value)}
          />

          <button
            className="feedback-btn"
            onClick={() => {
              if (!rating) { alert("Please select a rating."); return; }
              handleRate(rating);
              alert("Feedback submitted 🎉");
              setRating(0);
              setMessage("");
            }}
          >
            SEND FEEDBACK
          </button>
        </div>
      </div>

      <Footer />
    </>
  );
}

export default Details;