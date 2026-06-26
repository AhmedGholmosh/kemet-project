import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { Swiper, SwiperSlide } from "swiper/react";
import { Autoplay } from "swiper/modules";
import "swiper/css";
import "swiper/css/autoplay";

import fastApi from "../services/fastApi";
import "./featuredTours.css";

// ──────────────────────────────────────────────────────────
// Category filter options & Sample Data
// ──────────────────────────────────────────────────────────
const CATEGORIES = [
  "All", "Historical", "Cultural", "Beach", "Islamic",
  "Coptic", "Desert", "Archaeological", "Pharaonic",
];

const SAMPLE_CARDS = [
  {
    id: 1, name: "Karnak Temple Complex", category: "Pharaonic", rating: 4.9,
    image: "https://s27363.pcdn.co/wp-content/uploads/2020/01/Inside-Karnak-Temple-1.jpg.optimal.jpg",
    reviews: 3200, duration: 3, short_description: "The largest religious complex in the ancient world.",
  },
  {
    id: 2, name: "Philae Temple", category: "Historical", rating: 4.8,
    image: "https://d3rr2gvhjw0wwy.cloudfront.net/uploads/mandators/49581/file-manager/egypt-philae-temple.jpg",
    reviews: 2800, duration: 2, short_description: "Island sanctuary of the goddess Isis.",
  },
  {
    id: 3, name: "Abu Simbel Temples", category: "Pharaonic", rating: 4.95,
    image: "https://static.dezeen.com/uploads/2025/10/grand-egyptian-museum-heneghan-peng-architects-cultural-egypt-giza-architecture_dezeen_2364_hero.jpg",
    reviews: 4100, duration: 3, short_description: "Colossal monuments carved into a sandstone cliff by Ramses II.",
  },
  {
    id: 4, name: "Nubia Museum", category: "Cultural", rating: 4.7,
    image: "https://egymonuments.gov.eg/media/7664/60-162631-nubianmusuem_700x400.jpeg",
    reviews: 1500, duration: 2, short_description: "Award-winning museum dedicated to Nubian heritage.",
  },
];

// ──────────────────────────────────────────────────────────
// Sub-Components (Stars, Empty State)
// ──────────────────────────────────────────────────────────
function StarRating({ rating }) {
  const stars = Math.round(rating);
  return (
    <span className="ft_stars" aria-label={`${rating} out of 5 stars`}>
      {Array.from({ length: 5 }, (_, i) => (
        <span key={i} className={i < stars ? "ft_star filled" : "ft_star"}>★</span>
      ))}
    </span>
  );
}

function EmptyState() {
  return (
    <div className="ft_emptyState" role="status">
      <div className="ft_emptyIcon">🏛️</div>
      <h3>No recommendations found</h3>
      <p>Make sure the backend is running and the database is populated.</p>
    </div>
  );
}

// ──────────────────────────────────────────────────────────
// Individual Tour Card (Merged UI)
// ──────────────────────────────────────────────────────────
function TourCard({ tour, onCategoryClick, onViewDetails }) {
  const fallback = "https://upload.wikimedia.org/wikipedia/commons/thumb/6/6b/%D9%88%D8%A7%D8%AF%D9%89_%D8%A7%D9%84%D8%B1%D9%8A%D8%A7%D9%86_%D8%A7%D9%84%D9%81%D9%8A%D9%88%D9%85.jpg/250px-%D9%88%D8%A7%D8%AF%D9%89_%D8%A7%D9%84%D8%B1%D9%8A%D8%A7%D9%86_%D8%A7%D9%84%D9%81%D9%8A%D9%88%D9%85.jpg";

  // Derive display values — supports AI reco keys, Top Rated keys, and Event keys
  const name     = tour.name || tour.place_name || tour.event_name || tour.Name || tour.title || "Unknown";
  const sourceImg = tour.image || tour.thumbnail || tour.place_thumbnail || tour.event_thumbnail;
  const initialImage = sourceImg && sourceImg.trim() !== "" ? sourceImg : fallback;
  const [imgSrc, setImgSrc] = useState(initialImage);

  const rating   = parseFloat(tour.rating || tour.AverageRating || 0);
  const reviews  = tour.reviews || tour.TotalReviews || 0;
  const category = tour.category || tour.categories?.[0] || "General";
  const address  = tour.place_address || tour.event_address || tour.address || null;

  // Derive the correct ID for navigation
  const placeId = tour.PlaceID || tour.place_id || null;
  const eventId = tour.EventID || tour.event_id || null;
  const itemId  = placeId || eventId || tour.id;

  return (
    <div className="ft_card" role="article">
      <div className="ft_cardImage" style={{ backgroundImage: `url(${imgSrc})` }} role="img" aria-label={name}>
        <img src={imgSrc} alt={name} style={{ display: 'none' }} onError={() => setImgSrc(fallback)} />
        <div className="ft_ratingBadge">⭐ {rating ? rating.toFixed(1) : "New"}</div>
        <div className="ft_categoryTag">{category}</div>
      </div>
      <div className="ft_cardBody">
        <h3 className="ft_cardTitle">{name}</h3>
        <p className="ft_shortDesc" style={{ display: '-webkit-box', WebkitLineClamp: 3, WebkitBoxOrient: 'vertical', overflow: 'hidden', textOverflow: 'ellipsis' }}>
          {tour.short_description || "Discover the unique history and beauty of this incredible destination in Egypt."}
        </p>
        {address && <p className="ft_shortDesc">{address}</p>}
        {tour.StartDate && <p className="ft_shortDesc" style={{fontSize: '13px'}}>📅 {tour.StartDate}</p>}
        <div className="ft_metaRow">
          <StarRating rating={rating} />
          {reviews > 0 && <span className="ft_reviewCount">({reviews} reviews)</span>}
        </div>
        <div className="ft_bottomRow">
          <button className="ft_explore" style={{ marginLeft: 'auto' }} onClick={() => onViewDetails ? onViewDetails(itemId, placeId, eventId) : onCategoryClick?.(category)} aria-label={`View details for ${name}`}>
            View Details →
          </button>
        </div>
      </div>
    </div>
  );
}

// ──────────────────────────────────────────────────────────
// Reusable Slider Section (Merged Swiper Logic)
// ──────────────────────────────────────────────────────────
export function SliderSection({ title, tours, onCategoryClick, CardComponent = TourCard }) {
  const sliderNavigate = useNavigate();
  if (!tours || tours.length === 0) return null;

  const handleViewDetails = (itemId, placeId, eventId) => {
    // Determine type based on which ID was provided
    const isEvent = !!eventId && !placeId;
    const type = isEvent ? 'event' : 'place';
    const navId = isEvent ? (eventId || itemId) : (placeId || itemId);
    sliderNavigate(`/details/${navId}?type=${type}`);
  };

  return (
    <div className="ft_sliderSection">
      {title && <h2 className="ft_title" style={{ marginBottom: "20px" }}>{title}</h2>}
      <Swiper
        modules={[Autoplay]}
        spaceBetween={28}
        slidesPerView={4}
        loop={tours.length >= 4}
        autoplay={{ delay: 2500, disableOnInteraction: false }}
        breakpoints={{
          0: { slidesPerView: 1 },
          576: { slidesPerView: 2 },
          768: { slidesPerView: 3 },
          1024: { slidesPerView: 4 },
        }}
        style={{ paddingBottom: '30px' }}
      >
        {tours.map((tour, index) => (
          <SwiperSlide key={`${tour.EventID || tour.PlaceID || tour.id || index}`}>
            <CardComponent item={tour} tour={tour} onCategoryClick={onCategoryClick} onViewDetails={handleViewDetails} />
          </SwiperSlide>
        ))}
      </Swiper>
    </div>
  );
}

// ──────────────────────────────────────────────────────────
// Main Component
// ──────────────────────────────────────────────────────────
function FeaturedToursSection() {
  const [activeCategory, setActiveCategory] = useState("All");
  const [toursData, setToursData] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchRecommendations = async () => {
    const token = localStorage.getItem("token");
    if (!token) { setLoading(false); return; }
    setLoading(true); setError(null);
    try {
      const res = await fastApi.get('/api/solo');
      const result = res.data;
      if (result.status === "error") throw new Error(result.message || "Unknown server error");
      setToursData(Array.isArray(result.data) ? result.data : []);
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchRecommendations(); }, []);

  const handleCategoryClick = async (cat) => {
    setActiveCategory(cat);
    if (cat !== "All") {
      try { await fastApi.post('/api/track', { category: cat }); }
      catch (err) { console.warn("Could not send tracking event:", err); }
    }
    fetchRecommendations();
  };

  const displayedTours = activeCategory === "All"
    ? toursData
    : toursData.filter((t) => (t.category || "").toLowerCase() === activeCategory.toLowerCase());

  const uniqueTours = [...new Map(displayedTours.map(item => [item.id, item])).values()];
  const hasData = uniqueTours.length > 0;
  const useFallback = !loading && !error && toursData.length === 0;

  return (
    <section className="ft_wrapper" aria-label="AI Travel Recommendations">
      <div className="ft_header">
        <div className="ft_leftHeader">
          <h2 className="ft_title">Suggested For You</h2>
        </div>
      </div>

      {loading && (
        <div className="ft_loadingRow"><div className="ft_spinner" /><p>Loading recommendations…</p></div>
      )}

      {error && (
        <div className="ft_errorBanner">
          <strong>⚠️ Backend connection error:</strong> {error}
          <button className="ft_retryBtn" onClick={fetchRecommendations}>Retry</button>
        </div>
      )}

      {!loading && !error && (
        <>
          {/* Renders the Swiper Slider seamlessly */}
          {useFallback && <SliderSection tours={SAMPLE_CARDS} onCategoryClick={handleCategoryClick} />}
          {!useFallback && hasData && <SliderSection tours={uniqueTours} onCategoryClick={handleCategoryClick} />}
          {!useFallback && !hasData && <EmptyState />}
        </>
      )}
    </section>
  );
}

export default FeaturedToursSection;