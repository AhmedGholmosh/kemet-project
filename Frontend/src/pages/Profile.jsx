import { useEffect, useState, useRef } from "react";
import "./profile.css";
import "../components/featuredTours.css";
import { FiCheckCircle, FiMapPin, FiEdit3, FiTrash2 } from "react-icons/fi";
import { FaStar, FaHeart, FaBookmark, FaHistory } from "react-icons/fa";
import Navbar from "../components/Navbar";
import Footer from "../components/Footer";
import EventCard from "../components/EventCard";
import { useNavigate, useLocation, useParams } from "react-router-dom";
import djangoApi from "../services/djangoApi";

// ─── Swiper Imports ──────────────────────────────────────────────────────────
import SwiperCore from "swiper";
import { Swiper, SwiperSlide } from "swiper/react";
import "swiper/css";
import { Autoplay } from "swiper/modules";

SwiperCore.use([Autoplay]);

// ─── Skeleton card placeholder ────────────────────────────────────────────────
function SkeletonCard() {
  return (
    <div className="travel-card skeleton-card">
      <div className="skeleton skeleton-img" />
      <div className="travel-body">
        <div className="skeleton skeleton-title" />
        <div className="skeleton skeleton-line" />
        <div className="skeleton skeleton-line short" />
      </div>
    </div>
  );
}

// ─── Place card — uses same .ft_card system as EventCard ──────────────────────
function PlaceCard({ item, onViewDetails }) {
  const fallback = "https://images.unsplash.com/photo-1501785888041-af3ef285b470";

  // Derive display fields from raw backend keys OR from pre-mapped keys
  const title      = item.place_name      || item.event_name  || item.title      || "Unknown";
  const thumbnail  = item.place_thumbnail || item.event_thumbnail || item.thumbnail || fallback;
  const address    = item.place_address   || item.event_address   || item.address   || null;
  const rating     = item.place_rating    || item.event_rating    || item.rating    || null;
  const categories = item.place_categories || item.event_categories || [];
  const badge      = Array.isArray(categories) && categories.length > 0
    ? categories[0]
    : "General";

  // The canonical place/event id for routing & history tracking
  const placeId  = item.place_id || item.id || null;
  const eventId  = item.event_id || null;
  const routeId  = placeId || eventId;
  const imgSrc   = thumbnail;

  return (
    <div className="ft_card" role="article" style={{ cursor: "pointer" }}>
      <div
        className="ft_cardImage"
        style={{ backgroundImage: `url(${imgSrc})` }}
        role="img"
        aria-label={title}
      >
        <img src={imgSrc} alt={title} style={{ display: 'none' }} onError={(e) => { e.currentTarget.src = fallback; }} />
        <div className="ft_ratingBadge">
          ⭐ {rating ? parseFloat(rating).toFixed(1) : "N/A"}
        </div>
        <div className="ft_categoryTag">{badge}</div>
      </div>
      <div className="ft_cardBody">
        <h3 className="ft_cardTitle">{title}</h3>

        {address && (
          <div className="ft_metaRow">
            <span className="ft_reviewCount">
              📍 {address.substring(0, 25)}{address.length > 25 ? '...' : ''}
            </span>
          </div>
        )}

        <div className="ft_bottomRow">
          <span className="ft_duration">{badge}</span>
          <button
            className="ft_explore"
            onClick={(e) => {
              e.stopPropagation();
              onViewDetails(routeId, placeId, 'place');
            }}
            aria-label={`View Details for ${title}`}
          >
            View Details →
          </button>
        </div>
      </div>
    </div>
  );
}



// ─── Main Profile component ───────────────────────────────────────────────────
function Profile() {
  const navigate = useNavigate();
  const location = useLocation();
  const { id: routeUserId } = useParams();

  // If navigated from CelebritiesSlider, profileData will exist in router state
  const profileData = location.state?.profileData || null;
  const isViewingOther = !!profileData;

  // ── state ──────────────────────────────────────────────────────────────────
  const [loading,         setLoading]         = useState(true);
  const [error,           setError]           = useState("");
  const [profile,         setProfile]         = useState(null);

  // Always initialise as arrays to prevent .map crashes
  const [interests,       setInterests]       = useState([]);
  const [history,         setHistory]         = useState([]);
  const [wishlist,        setWishlist]        = useState([]);
  const [favorites,       setFavorites]       = useState([]);
  const [sectionsLoading, setSectionsLoading] = useState(true);

  // Avatar / picture state
  const [avatarPreview,   setAvatarPreview]   = useState(null); // transient local blob preview
  const [picLoading,      setPicLoading]       = useState(false);
  const [picError,        setPicError]         = useState("");

  // Hidden file input ref
  const avatarFileRef = useRef(null);

  const sectionRefs = useRef({});

  // ── Editing state ──────────────────────────────────────────────────────────
  const [editing,    setEditing]    = useState(false);
  const [editForm,   setEditForm]   = useState({});
  const [saveStatus, setSaveStatus] = useState("");

  // ── Nationalities for the edit dropdown ───────────────────────────────────
  const [nationalities,   setNationalities]   = useState([]);
  const [loadingNats,     setLoadingNats]     = useState(false);

  // ─── Bulletproof array extractor ──────────────────────────────────────────
  const getSafeArray = (response) => {
    if (response?.status !== "fulfilled") return [];
    const data = response.value?.data;
    if (!data) return [];
    if (Array.isArray(data)) return data;
    if (Array.isArray(data.places))  return data.places;
    if (Array.isArray(data.events))  return data.events;
    if (Array.isArray(data.results)) return data.results;
    return [];
  };

  // ── Fetch profile on mount (skip when viewing someone else's profile) ──────
  useEffect(() => {
    // Public view: no API calls needed — all data comes from router state
    if (isViewingOther) {
      setLoading(false);
      setSectionsLoading(false);
      return;
    }

    const load = async () => {
      try {
        // 1. Core profile data  ── GET /profile/
        const profileRes  = await djangoApi.get(`/profile/`);
        const profileData = profileRes.data || {};
        setProfile(profileData);
        setEditForm({
          first_name:      profileData.first_name || profileData.First_Name || "",
          last_name:       profileData.last_name  || profileData.Last_Name  || "",
          username:        profileData.username   || "",
          birth_date:      profileData.birth_date || profileData.BirthDate  || "",
          nationality_id:  profileData.nationality_id  ?? "",
        });

        setLoading(false);

        // 2. Parallel fetch of collections
        setSectionsLoading(true);
        const [
          interestRes, 
          historyRes, 
          wishPlacesRes, 
          wishEventsRes, 
          favPlacesRes, 
          favEventsRes
        ] = await Promise.allSettled([
          djangoApi.get(`/profile/interests/`),
          djangoApi.get(`/profile/history/`),
          djangoApi.get(`/profile/wishlist/?type=place`),
          djangoApi.get(`/profile/wishlist/?type=event`),
          djangoApi.get(`/profile/favorites/?type=place`),
          djangoApi.get(`/profile/favorites/?type=event`),
        ]);

        setInterests(getSafeArray(interestRes));
        setHistory  (getSafeArray(historyRes));
        
        // Merge places and events
        setWishlist ([...getSafeArray(wishPlacesRes), ...getSafeArray(wishEventsRes)]);
        setFavorites([...getSafeArray(favPlacesRes), ...getSafeArray(favEventsRes)]);

      } catch (err) {
        if (err.response && err.response.status === 401) {
          localStorage.clear();
          navigate("/");
          return;
        }
        setError("Failed to load your profile. Please try again later.");
        setLoading(false);
      } finally {
        setSectionsLoading(false);
      }
    };

    load();
  }, [navigate, isViewingOther]);

  // ── Lazy-load nationalities when edit mode is opened ──────────────────────
  useEffect(() => {
    if (!editing || nationalities.length > 0) return;
    setLoadingNats(true);
    djangoApi.get(`/profile/nationalities/`)
      .then((res) => {
        const data = res.data;
        setNationalities(Array.isArray(data) ? data : data.results || []);
      })
      .catch(() => {})
      .finally(() => setLoadingNats(false));
  }, [editing, nationalities.length]);
// ── Auto-scroll to section matching exactly the "Jump to" behavior ──
  useEffect(() => {
    if (!sectionsLoading && location.hash) {
      const targetId = location.hash.substring(1); // هياخد الكلمة اللي بعد الـ # (زي favorites)
      
      // تأخير بسيط عشان نضمن إن الداتا اترسمت
      setTimeout(() => {
        // بنستخدم نفس الـ ref بتاع الـ Jump to بالظبط
        const sectionEl = sectionRefs.current[targetId];
        if (sectionEl) {
          sectionEl.scrollIntoView({ behavior: "smooth", block: "start" });
        }
      }, 150);
    }
  }, [location.hash, sectionsLoading]);
  // ── Helpers ────────────────────────────────────────────────────────────────
  const scrollTo = (id) =>
    sectionRefs.current[id]?.scrollIntoView({ behavior: "smooth" });

  // ── PATCH /profile/ ────────────────────────────────────────────────────────
  const handleSave = async () => {
    // 1. Frontend Validation
    if (editForm.username && !/[A-Z]/.test(editForm.username)) {
      alert("Username must contain at least one uppercase letter.");
      return;
    }

    setSaveStatus("saving");
    try {
      const payload = {};
      
      // 2. Smart Payload: only include keys that actually changed
      const origFirstName = profile?.first_name || profile?.First_Name || "";
      if (editForm.first_name !== origFirstName) payload.first_name = editForm.first_name;

      const origLastName = profile?.last_name || profile?.Last_Name || "";
      if (editForm.last_name !== origLastName) payload.last_name = editForm.last_name;

      const origUsername = profile?.username || "";
      if (editForm.username !== origUsername) payload.username = editForm.username;

      const origBirthDate = profile?.birth_date || profile?.BirthDate || "";
      if (editForm.birth_date !== origBirthDate) payload.birth_date = editForm.birth_date;

      const origNat = profile?.nationality_id ?? "";
      if (editForm.nationality_id !== origNat) {
        if (!editForm.nationality_id && editForm.nationality_id !== 0) {
          payload.nationality_id = null; // Send null to clear FK
        } else {
          payload.nationality_id = Number(editForm.nationality_id);
        }
      }

      // Clean up empty strings for changed fields to avoid DRF validation errors
      if (payload.birth_date === "") delete payload.birth_date;
      if (payload.first_name === "") delete payload.first_name;
      if (payload.last_name === "") delete payload.last_name;
      if (payload.username === "") delete payload.username;

      // If nothing actually changed, just close edit mode immediately
      if (Object.keys(payload).length === 0) {
        setEditing(false);
        setSaveStatus("");
        return;
      }

      const res = await djangoApi.patch(`/profile/`, payload);
      // Backend returns { detail, profile } or just the profile object
      const updated = res.data?.profile || res.data;
      setProfile(updated);
      setEditing(false);
      setSaveStatus("saved");
      setTimeout(() => setSaveStatus(""), 2500);
    } catch (err) {
      console.error("Validation Errors:", err.response?.data);
      setSaveStatus("error");
      setTimeout(() => setSaveStatus(""), 3000);
    }
  };

  // ── POST /profile/picture/ — native file upload via FormData ──────────────
  const handleFileUpload = async (file) => {
    if (!file) return;
    // Instant local preview while uploading
    const previewUrl = URL.createObjectURL(file);
    setAvatarPreview(previewUrl);
    setPicLoading(true);
    setPicError("");
    try {
      const formData = new FormData();
      formData.append("image", file); // Django reads request.FILES.get('image')
      const res = await djangoApi.post(`/profile/picture/`, formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      const newUrl = res.data?.image_url || previewUrl;
      setProfile((prev) => ({ ...prev, picture_url: newUrl }));
      setAvatarPreview(null); // let profile.picture_url drive the src
    } catch (err) {
      setPicError("Upload failed. Max 5 MB — JPEG, PNG, GIF or WEBP only.");
      setAvatarPreview(null); // revert preview on error
    } finally {
      setPicLoading(false);
      // Reset the file input so the same file can be re-selected
      if (avatarFileRef.current) avatarFileRef.current.value = "";
    }
  };

  // ── DELETE /profile/picture/ ───────────────────────────────────────────────
  const handlePictureDelete = async () => {
    if (!window.confirm("Remove your profile picture?")) return;
    try {
      await djangoApi.delete(`/profile/picture/`);
      setProfile((prev) => ({ ...prev, picture_url: null }));
      setAvatarPreview(null);
    } catch (err) {
      // 404 means no picture existed — treat as success
      if (err.response?.status !== 404) {
        alert("Could not delete picture. Please try again.");
      } else {
        setProfile((prev) => ({ ...prev, picture_url: null }));
        setAvatarPreview(null);
      }
    }
  };

  // ── "View Details" handler ─────────────────────────────────────────────────
  // Fires POST /history/ to record the view, THEN navigates (never blocks nav).
  // Mirrors Results.jsx: goToDetails(id, isEvent ? 'event' : 'place')
  const handleViewDetails = (routeId, placeId, itemType) => {
    if (!routeId) return;
    // Fire-and-forget history tracking — never block navigation
    if (placeId) {
      djangoApi.post(`/profile/history/`, { place_id: placeId }).catch(() => {
        // intentionally swallowed
      });
    }
    const query = itemType ? `?type=${itemType}` : '';
    navigate(`/details/${routeId}${query}`);
  };

  // ── Derived avatar URL ─────────────────────────────────────────────────────
  const avatarFallback = `https://ui-avatars.com/api/?name=${encodeURIComponent(
    isViewingOther
      ? (profileData.name || "User")
      : (profile
          ? `${profile.First_Name || profile.first_name || "U"} ${profile.Last_Name || profile.last_name || ""}`
          : "User")
  )}&background=D0872E&color=fff&size=200`;

  const safeInterests = Array.isArray(interests) ? interests : [];

  // ── Build sections directly from raw backend arrays ────────────────────────
  // PlaceCard now accepts raw backend keys directly — no pre-mapping needed.
  const sections = [
    { id: "history",   title: "Travel History", icon: <FaHistory />,  items: Array.isArray(history)   ? history   : [] },
    { id: "wishlist",  title: "Wish List",       icon: <FaBookmark />, items: Array.isArray(wishlist)  ? wishlist  : [] },
    { id: "favorites", title: "Favourites",      icon: <FaHeart />,   items: Array.isArray(favorites) ? favorites : [] },
  ].filter((s) => s.items.length > 0 || sectionsLoading);

  // ── Render: full-page loading ──────────────────────────────────────────────
  if (loading) {
    return (
      <>
        <Navbar />
        <div className="profile-loading-screen">
          <div className="profile-spinner" />
          <p>Loading your profile…</p>
        </div>
      </>
    );
  }

  // ── Render: error ──────────────────────────────────────────────────────────
  if (error) {
    return (
      <>
        <Navbar />
        <div className="profile-loading-screen">
          <p style={{ color: "#D0872E", fontWeight: 600 }}>{error}</p>
        </div>
      </>
    );
  }

  // ── Main render ────────────────────────────────────────────────────────────
  return (
    <>
      <Navbar />

      <div className="profile-wrapper">
        <div className={`profile-container${isViewingOther ? ' public-centered-layout' : ''}`}>

          {/* ═══════════════ LEFT SIDEBAR ═══════════════ */}
          <div className="profile-left">

            <div className="user-box">
              <img
                src={
                  isViewingOther
                    ? (profileData.photo || avatarFallback)
                    : (avatarPreview || profile?.picture_url || avatarFallback)
                }
                alt="Avatar"
                className="avatar"
                onError={(e) => { e.currentTarget.src = avatarFallback; }}
              />

              <div>
              <h2>
                  {isViewingOther
                    ? profileData.name
                    : `${profile?.First_Name || profile?.first_name || ""} ${profile?.Last_Name || profile?.last_name || ""}`
                  }
                </h2>
                <p style={{ color: "#888", fontSize: 14 }}>
                  @{isViewingOther ? profileData.username : profile?.username}
                </p>

              {!isViewingOther && (
                <div className="avatar-actions">
                  {/* Hidden file input — triggered by the edit button below */}
                  <input
                    ref={avatarFileRef}
                    id="avatar-file-input"
                    type="file"
                    accept="image/jpeg,image/png,image/gif,image/webp"
                    style={{ display: "none" }}
                    onChange={(e) => handleFileUpload(e.target.files[0])}
                  />

                  {/* Upload → triggers hidden file input */}
                  <button
                    id="avatar-upload-btn"
                    className="icon-btn edit"
                    title={picLoading ? "Uploading…" : "Change profile picture"}
                    disabled={picLoading}
                    onClick={() => { setPicError(""); avatarFileRef.current?.click(); }}
                  >
                    <FiEdit3 />
                  </button>

                  {/* Delete → DELETE /profile/picture/ */}
                  <button
                    id="avatar-delete-btn"
                    className="icon-btn delete"
                    title="Remove profile picture"
                    onClick={handlePictureDelete}
                  >
                    <FiTrash2 />
                  </button>
                </div>
              )}

                {/* Inline picture error */}
                {picError && (
                  <p className="save-feedback error-msg" style={{ marginTop: 6 }}>
                    {picError}
                  </p>
                )}
              </div>
            </div>

            {/* ── Personal Information ── */}
            <div className="info-section">
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <h3>Personal Information</h3>
                {!editing && !isViewingOther && (
                  <button
                    className="edit-btn"
                    onClick={() => setEditing(true)}
                    id="profile-edit-btn"
                  >
                    Edit
                  </button>
                )}
              </div>

              {isViewingOther ? (
                /* ── Public View: show only Nationality & Age ── */
                <>
                  <div className="info-row">
                    <span>Nationality</span>
                    <div>
                      {profileData.nationality || "—"}
                      {profileData.nationality && <FiCheckCircle className="check" />}
                    </div>
                  </div>

                  <div className="info-row">
                    <span>Age</span>
                    <div>
                      {profileData.age != null ? `${profileData.age} yrs` : "—"}
                      {profileData.age != null && <FiCheckCircle className="check" />}
                    </div>
                  </div>
                </>
              ) : !editing ? (
                <>
                  <div className="info-row">
                    <span>Email</span>
                    <div>
                      {profile?.Email || profile?.email}
                      <FiCheckCircle className="check" />
                    </div>
                  </div>

                  <div className="info-row">
                    <span>Nationality</span>
                    <div>
                      {profile?.nationality_name || "—"}
                      {profile?.nationality_name && <FiCheckCircle className="check" />}
                    </div>
                  </div>

                  <div className="info-row">
                    <span>Age</span>
                    <div>
                      {profile?.age != null ? `${profile.age} yrs` : "—"}
                      {profile?.age != null && <FiCheckCircle className="check" />}
                    </div>
                  </div>

                  <div className="info-row">
                    <span>Username</span>
                    <div>@{profile?.username}</div>
                  </div>
                </>
              ) : (
                /* ── Edit form ── PATCH /profile/ */
                <div className="edit-form">
                  <label>First Name</label>
                  <input
                    id="edit-first-name"
                    value={editForm.first_name}
                    onChange={(e) => setEditForm({ ...editForm, first_name: e.target.value })}
                  />

                  <label>Last Name</label>
                  <input
                    id="edit-last-name"
                    value={editForm.last_name}
                    onChange={(e) => setEditForm({ ...editForm, last_name: e.target.value })}
                  />

                  <label>Username</label>
                  <input
                    id="edit-username"
                    value={editForm.username}
                    onChange={(e) => setEditForm({ ...editForm, username: e.target.value })}
                  />

                  <label>Date of Birth</label>
                  <input
                    id="edit-birthdate"
                    type="date"
                    value={editForm.birth_date}
                    onChange={(e) => setEditForm({ ...editForm, birth_date: e.target.value })}
                  />

                  <label>Nationality</label>
                  {loadingNats ? (
                    <p style={{ fontSize: 12, color: "#aaa" }}>Loading nationalities…</p>
                  ) : (
                    <select
                      id="edit-nationality"
                      className="nationality-select"
                      value={editForm.nationality_id}
                      onChange={(e) => setEditForm({ ...editForm, nationality_id: e.target.value })}
                    >
                      <option value="">— Select nationality —</option>
                      {nationalities.map((n) => (
                        <option key={n.NationalityID} value={n.NationalityID}>
                          {n.Nationality_Name}
                        </option>
                      ))}
                    </select>
                  )}

                  <div className="edit-actions">
                    <button
                      id="profile-save-btn"
                      className="save-btn"
                      onClick={handleSave}
                      disabled={saveStatus === "saving"}
                    >
                      {saveStatus === "saving" ? "Saving…" : "Save"}
                    </button>
                    <button
                      id="profile-cancel-btn"
                      className="cancel-btn"
                      onClick={() => { setEditing(false); setSaveStatus(""); }}
                    >
                      Cancel
                    </button>
                  </div>

                  {saveStatus === "saved" && (
                    <p className="save-feedback success">✓ Profile updated!</p>
                  )}
                  {saveStatus === "error" && (
                    <p className="save-feedback error-msg">✗ Update failed. Try again.</p>
                  )}
                </div>
              )}
            </div>

            {/* ── Interests ── */}
            {isViewingOther && profileData.interest ? (
              <div className="interests">
                <h3>Interests</h3>
                <div className="interest-list">
                  {profileData.interest.split(',').map((tag, idx) => (
                    <span key={idx} className="interest-badge">
                      {tag.trim()}
                    </span>
                  ))}
                </div>
              </div>
            ) : (
              safeInterests.length > 0 && (
                <div className="interests">
                  <h3>Interests</h3>
                  <div className="interest-list">
                    {safeInterests.map((i) => (
                      <span key={i.CategoryID || i.id || Math.random()} className="interest-badge">
                        {i.Name || i.title}
                      </span>
                    ))}
                  </div>
                </div>
              )
            )}

            {/* ── Quick-jump nav (hidden in public view) ── */}
            {!isViewingOther && sections.length > 0 && (
              <div className="interests" style={{ marginTop: 24 }}>
                <h3>Jump to</h3>
                <div className="interest-list">
                  {sections.map((s) => (
                    <span
                      key={s.id}
                      className="interest-badge"
                      onClick={() => scrollTo(s.id)}
                      style={{ cursor: "pointer", display: "flex", alignItems: "center", gap: 6 }}
                    >
                      {s.icon} {s.title}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* ═══════════════ RIGHT CONTENT (hidden in public view) ═══════════════ */}
          {!isViewingOther && (
            <div className="profile-right">
              {sectionsLoading ? (
                <div className="section-block">
                  <h3>Loading your collections…</h3>
                  <div className="cards-grid">
                    {Array.from({ length: 3 }).map((_, i) => (
                      <SkeletonCard key={i} />
                    ))}
                  </div>
                </div>
              ) : sections.length === 0 ? (
                <div className="empty-state">
                  <p>Nothing saved yet — start exploring Kemet!</p>
                </div>
              ) : (
                sections.map((section) => (
                  <div
                    key={section.id}
                    className="section-block"
                    ref={(el) => (sectionRefs.current[section.id] = el)}
                  >
                    <h3 style={{ display: "flex", alignItems: "center", gap: 8 }}>
                      {section.icon} {section.title}
                      <span className="section-count">({section.items.length})</span>
                    </h3>

                    <Swiper
                      modules={[Autoplay]}
                      spaceBetween={20}
                      slidesPerView={3}
                      loop={section.items.length > 3}
                      autoplay={{
                        delay: 2000,
                        disableOnInteraction: false,
                      }}
                      breakpoints={{
                        0:    { slidesPerView: 1 },
                        768:  { slidesPerView: 2 },
                        1024: { slidesPerView: 3 },
                      }}
                    >
                      {section.items.map((item, idx) => {
                        // Build a stable key from the best available id
                        const key =
                          item.place_id   ??
                          item.FavoriteID ??
                          item.ListID     ??
                          item.event_id   ??
                          idx;
                        return (
                          <SwiperSlide key={key}>
                            {item.event_name || item.event_id ? (
                              <EventCard item={item} onViewDetails={(id, _placeId) => handleViewDetails(id, null, 'event')} />
                            ) : (
                              <PlaceCard item={item} onViewDetails={handleViewDetails} />
                            )}
                          </SwiperSlide>
                        );
                      })}
                    </Swiper>
                  </div>
                ))
              )}
            </div>
          )}
        </div>
      </div>

      <Footer />
    </>
  );
}

export default Profile;