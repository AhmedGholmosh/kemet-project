import { useState, useEffect } from "react";
import { useLocation, useNavigate } from "react-router-dom";

import { Swiper, SwiperSlide } from "swiper/react";
import { Autoplay, Pagination } from "swiper/modules";

import "swiper/css";
import "swiper/css/pagination";

import "./CelebritiesSlider.css";

export default function FamousPeopleSlider() {
  const navigate = useNavigate();
  const location = useLocation();

  const category = location.state?.category || "Cultural";

  const [activeIndex, setActiveIndex] = useState(0);
  const [eventData, setEventData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [statusMsg, setStatusMsg] = useState("");

  useEffect(() => {
    const fetchEventData = async () => {
      try {
        const token = localStorage.getItem("token");
        const res = await fetch(`http://127.0.0.1:8001/api/community-event?category=${category}`, {
          headers: {
            "Authorization": `Bearer ${token?.replace(/"/g, '')}`
          }
        });
        
        if (!res.ok) {
          throw new Error("Failed to fetch community event");
        }
        
        const data = await res.json();
        
        if (data.status === "searching") {
          setStatusMsg(data.message || "Gathering more explorers...");
          setLoading(false);
        } else if (data.status === "success") {
          setEventData(data.data);
          setLoading(false);
        }
      } catch (err) {
        console.error("Error fetching community event:", err);
        setStatusMsg("Failed to load community event.");
        setLoading(false);
      }
    };
    
    fetchEventData();
  }, [category]);

  if (loading) {
    return (
      <section className="fps-section">
        <div className="fps-container" style={{ textAlign: "center", padding: "100px 0" }}>
          <h2>Loading event...</h2>
        </div>
      </section>
    );
  }

  if (statusMsg && !eventData) {
    return (
      <section className="fps-section">
        <div className="fps-container" style={{ textAlign: "center", padding: "100px 0" }}>
          <h2>{statusMsg}</h2>
        </div>
      </section>
    );
  }

  return (
    <section 
      className="fps-section"
      style={{ 
        backgroundImage: eventData?.location?.image 
          ? `linear-gradient(to left, #d0872ec1 20%, #00000088), url(${eventData.location.image})` 
          : `linear-gradient(to left, #d0872ec1 20%, #00000088), url('/default-bg.jpg')` 
      }}
    >
      <div className="fps-container">

        {/* HERO */}
        <div className="fps-hero">
          <div className="fps-content">

            {/* 🔥 MODIFIED HERE */}
            <h3>Recommended For You</h3>
            <h3>Group Harmony: {eventData.harmony_percentage}%</h3>

            <h1>{eventData.location.name}</h1>

            <p>{eventData.location.short_description || eventData.location.description}</p>
          </div>
        </div>

        {/* HEADER */}
        <div className="fps-header">
          <div>
            <h2>People with same interests as you</h2>
            <div className="fps-subtitle">
              TOP RISING
            </div>
          </div>
        </div>

        {/* SWIPER */}
        <Swiper
          modules={[Autoplay, Pagination]}
          className="fps-swiper"
          slidesPerView={4}
          spaceBetween={30}
          loop={true}
          speed={600}
          grabCursor={true}
          autoplay={{
            delay: 2000,
            disableOnInteraction: false,
          }}
          pagination={{
            clickable: true,
          }}
          onSlideChange={(swiper) => setActiveIndex(swiper.realIndex)}
          breakpoints={{
            0: { slidesPerView: 1 },
            600: { slidesPerView: 2 },
            900: { slidesPerView: 3 },
            1200: { slidesPerView: 4 },
          }}
        >
          {eventData.attendees.map((item, idx) => (
            <SwiperSlide key={item.id || idx}>
              <div className="fps-card">

                <div
                  className="fps-image-box"
                  onClick={() => navigate(`/profile/${item.user_id}`, { state: { profileData: item } })}
                  style={{ cursor: "pointer" }}
                >
                  <img
                    src={item.photo || 'https://randomuser.me/api/portraits/lego/1.jpg'}
                    alt={item.name}
                    className="fps-image"
                  />
                </div>

                <div className="fps-bottom-row">

                  <div className="fps-rating-circle">
                    <svg width="55" height="55" viewBox="0 0 70 70">
                      <circle className="fps-rating-bg" cx="35" cy="35" r="30" />

                      <circle
                        className="fps-rating-progress"
                        cx="35"
                        cy="35"
                        r="30"
                        style={{
                          strokeDashoffset:
                            188.5 - (188.5 * (item.match_score || eventData.harmony_percentage)) / 100,
                        }}
                      />
                    </svg>

                    <span>{item.match_score || eventData.harmony_percentage}%</span>
                  </div>

                  <div className="fps-name">
                    {item.name}
                    {item.interest && <div style={{ fontSize: "12px", color: "#888", marginTop: "2px" }}>{item.interest}</div>}
                  </div>

                </div>

              </div>
            </SwiperSlide>
          ))}
        </Swiper>

      </div>
    </section>
  );
}