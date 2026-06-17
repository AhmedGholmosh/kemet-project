import React from "react";
import { FiMapPin } from "react-icons/fi";
import { FaStar } from "react-icons/fa";
import "./featuredTours.css";

export default function EventCard({ item, onViewDetails }) {
  const fallback = "https://images.unsplash.com/photo-1501785888041-af3ef285b470";

  // Derive display fields — actual backend keys: Name, thumbnail, address, EventID, StartDate
  const title      = item.Name      || item.event_name  || item.name      || item.title      || "Unknown Event";
  const thumbnail  = item.thumbnail || item.event_thumbnail || item.event_image || fallback;
  const address    = item.address   || item.event_address   || null;
  const rating     = item.AverageRating   || item.event_rating    || item.rating    || null;
  const startDate  = item.StartDate       || item.start_date || null;
  const categories = item.categories      || item.event_categories || [];
  const badge      = Array.isArray(categories) && categories.length > 0
    ? categories[0]
    : "Event";

  // The canonical event id for routing
  const eventId  = item.EventID || item.event_id || item.id || null;
  const routeId  = eventId;
  const imgSrc = thumbnail;

  return (
    <div
      className="ft_card"
      role="article"
      style={{ cursor: "pointer" }}
    >
      <div
        className="ft_cardImage"
        style={{ backgroundImage: `url(${imgSrc})` }}
        role="img"
        aria-label={title}
      >
        <img src={imgSrc} alt={title} style={{ display: 'none' }} onError={(e) => { e.currentTarget.src = fallback; }} />
        <div className="ft_ratingBadge">
          ⭐ {rating ? parseFloat(rating).toFixed(1) : "New"}
        </div>
        <div className="ft_categoryTag">{badge}</div>
      </div>
      <div className="ft_cardBody">
        <h3 className="ft_cardTitle">{title}</h3>
        
        <div className="ft_metaRow">
          {startDate ? (
            <span className="ft_reviewCount">📅 {startDate}</span>
          ) : (
            <span className="ft_reviewCount">📅 Coming Soon</span>
          )}
        </div>
        
        <div className="ft_bottomRow">
          <span className="ft_duration">
            📍 {address ? address.substring(0, 20) + (address.length > 20 ? '...' : '') : "TBA"}
          </span>
          <button 
            className="ft_explore" 
            onClick={(e) => {
              e.stopPropagation();
              onViewDetails(routeId, null, eventId);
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
