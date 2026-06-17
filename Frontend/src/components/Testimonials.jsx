import React from "react";
import { Swiper, SwiperSlide } from "swiper/react";
import { Navigation, Pagination } from "swiper/modules";

import "swiper/css";
import "swiper/css/navigation";
import "swiper/css/pagination";
import "./testimonials.css";

export default function Testimonials() {
  const testimonials = [
    {
      name: "Jonathan Blue",
      role: "Manager",
      img: "https://randomuser.me/api/portraits/men/32.jpg",
    },
    {
      name: "Adam Gilchrist",
      role: "Manager",
      img: "https://randomuser.me/api/portraits/men/75.jpg",
    },
    {
      name: "David Miller",
      role: "Manager",
      img: "https://randomuser.me/api/portraits/men/55.jpg",
    },
    {
      name: "Michael Clark",
      role: "Manager",
      img: "https://randomuser.me/api/portraits/men/60.jpg",
    },
    {
      name: "Chris Jordan",
      role: "Manager",
      img: "https://randomuser.me/api/portraits/men/45.jpg",
    },
    {
      name: "Steve Smith",
      role: "Manager",
      img: "https://randomuser.me/api/portraits/men/15.jpg",
    },
  ];

  return (
    <>
     

      <section className="ts-section">
        <div className="ts-container">

          <span className="ts-subtitle">Testimonials</span>
          <h2 className="ts-title">Love from our Clients</h2>

          <div className="ts-prev">← Back</div>
          <div className="ts-next">→ Next</div>

          <Swiper
            modules={[Navigation, Pagination]}
            spaceBetween={30}
            slidesPerView={2}
            loop={true}
            navigation={{
              nextEl: ".ts-next",
              prevEl: ".ts-prev",
            }}
            pagination={{
              el: ".ts-pagination",
              clickable: true,
            }}
            breakpoints={{
              0: { slidesPerView: 1 },
              768: { slidesPerView: 2 },
            }}
            className="ts-swiper"
          >
            {testimonials.map((item, index) => (
              <SwiperSlide key={index}>
                <div className="ts-card">
                  <div className="ts-card-header">
                    <div className="ts-profile">
                      <img src={item.img} alt="" />
                      <div>
                        <h4>{item.name}</h4>
                        <span>{item.role}</span>
                      </div>
                    </div>
                    <div className="ts-stars">★★★★★</div>
                  </div>
                  <p>
                    "Fames gravida nullam lectus vivara placerat ultrices.
                    Lorem ipsum dolor sit amet nullam consectetur. Vel est ac
                    sit amet tincidunt vel turpis penatibus."
                  </p>
                </div>
              </SwiperSlide>
            ))}
          </Swiper>

          <div className="ts-pagination"></div>

        </div>
      </section>
    </>
  );
}