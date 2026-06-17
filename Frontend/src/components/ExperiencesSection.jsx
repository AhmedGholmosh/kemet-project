import { Swiper, SwiperSlide } from "swiper/react";
import { Navigation } from "swiper/modules";
import { useRef, useState, useEffect } from "react";
import "swiper/css";
import "./experiencesSection.css";
import djangoApi from "../services/djangoApi";

function ExperiencesPremium() {
  const swiperRef = useRef(null);
  const [events, setEvents] = useState([]);

  useEffect(() => {
    djangoApi.get('/explore/events/slider/')
      .then(res => {
        const data = res.data?.results || res.data;
        setEvents(Array.isArray(data) ? data : []);
      })
      .catch(err => console.error("Error fetching events:", err));
  }, []);

  useEffect(() => {
    console.log("Events State Updated:", events);
  }, [events]);

  if (events.length === 0) return null;


  return (
    <section className="expPremium_wrapper">

      <div className="expPremium_header">
        <span className="expPremium_subtitle">
          GO BACK IN TIME
        </span>

        <h2 className="expPremium_title">
          With our top experiences
        </h2>

        <p className="expPremium_description">
          magnificent monuments, lush delta, and with its long past and
          welcoming, story loving people.
        </p>
      </div>

      <div className="expPremium_sliderArea">

        <button
          className="expPremium_nav expPremium_navLeft"
          onClick={() => swiperRef.current?.slidePrev()}
        >
          <span className="expPremium_arrow">←</span>
          <span className="expPremium_navText">BACK</span>
        </button>

      <Swiper
  onSwiper={(swiper) => (swiperRef.current = swiper)}
  modules={[Navigation]}
  slidesPerView={3}
  centeredSlides={true}
  spaceBetween={60}
  loop={events.length >= 3}
  speed={800}
  className="expPremium_swiper"

  breakpoints={{
    0: {
      slidesPerView: 1,
      spaceBetween: 20
    },
    768: {
      slidesPerView: 2,
      spaceBetween: 40
    },
    1024: {
      slidesPerView: 3,
      spaceBetween: 60
    }
  }}
>
          {events.map((item, index) => {
            const name = item.Name || item.event_name || item.name || item.title;
            const thumbnail = item.thumbnail || item.event_thumbnail || item.image || "/images/1.jpg";
            const address = item.address || item.event_address || item.location;
            const startDate = item.StartDate || item.start_date;
            const category = item.categories?.[0] || 'General';
            
            return (
              <SwiperSlide key={item.EventID || item.event_id || item.id || index}>
                <div
                  className="expPremium_card"
                  style={{ backgroundImage: `url(${thumbnail})` }}
                >
                  <div className="expPremium_gradient"></div>

                  <div className="expPremium_cardContent">
                    <span className="expPremium_location">
                      {address}
                    </span>
                    <h3 className="expPremium_cardTitle">
                      {name}
                    </h3>
                    {startDate && (
                      <p style={{color: '#ddd', fontSize: '14px', marginTop: '5px'}}>{startDate}</p>
                    )}
                    <span style={{background: 'rgba(208, 135, 46, 0.8)', padding: '2px 8px', borderRadius: '4px', fontSize: '12px', color: '#fff', marginTop: '5px', display: 'inline-block'}}>
                      {category}
                    </span>
                  </div>
                </div>
              </SwiperSlide>
            );
          })}
        </Swiper>

        <button
          className="expPremium_nav expPremium_navRight"
          onClick={() => swiperRef.current?.slideNext()}
        >
          <span className="expPremium_arrow">→</span>
          <span className="expPremium_navText">NEXT</span>
        </button>

      </div>
    </section>
  );
}

export default ExperiencesPremium;