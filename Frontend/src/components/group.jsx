import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import "./group.css";

import { Swiper, SwiperSlide } from "swiper/react";
import "swiper/css";
import "swiper/css/autoplay";

import { Autoplay } from "swiper/modules";

function FeaturedToursSection() {
  const [tours, setTours] = useState([]);
  const navigate = useNavigate();

  useEffect(() => {
    const fetchTours = async () => {
      try {
        const token = localStorage.getItem("token");
        const res = await fetch("http://127.0.0.1:8001/api/community-events", {
          headers: {
            "Authorization": `Bearer ${token?.replace(/"/g, '')}`
          }
        });
        const data = await res.json();
        if (data.status === "success") {
          setTours(data.data);
        }
      } catch (err) {
        console.error("Failed to fetch tours:", err);
      }
    };
    fetchTours();
  }, []);

  return (
    <section className="ft_wrapper1cd">

      {/* Header Center */}
     <div className="ft_header">
  <h2 className="ft_title">Explore Amazing Tours</h2>
  <p className="ft_desc">
    Discover handpicked destinations, unique experiences, and the best trips tailored just for you.
  </p>
</div>

      <Swiper
        modules={[Autoplay]}
        spaceBetween={20}
        slidesPerView={4}
        loop={true}
        autoplay={{
          delay: 2500,
          disableOnInteraction: false,
        }}
        breakpoints={{
          0: { slidesPerView: 1 },
          576: { slidesPerView: 2 },
          768: { slidesPerView: 3 },
          1024: { slidesPerView: 4 },
        }}
      >
        {tours.map((tour, idx) => (
          <SwiperSlide key={idx}>
            <div className="ft_card">

              <div
                className="ft_cardImage"
                style={{ backgroundImage: `url(${tour.location.image})` }}
              >
                <div className="ft_rating">⭐ {tour.location.rating}</div>
              </div>

              <div className="ft_cardBody">
                <span className="ft_country">{tour.category}</span>
                <h3 className="ft_cardTitle">{tour.location.name}</h3>

                <div className="ft_duration" style={{ marginTop: '10px', marginBottom: '10px', fontWeight: 'bold' }}>
                  Harmony: {tour.harmony_percentage}%
                </div>

                <div 
                  className="ft_explore" 
                  onClick={() => navigate('/community', { state: { category: tour.category } })}
                  style={{ cursor: 'pointer' }}
                >
                  Explore more →
                </div>
              </div>

            </div>
          </SwiperSlide>
        ))}
      </Swiper>

    </section>
  );
}

export default FeaturedToursSection;