import { useState, useEffect } from "react";
import "swiper/css";
import "swiper/css/autoplay";
import djangoApi from "../services/djangoApi";
import { SliderSection } from "./FeaturedToursSection";
import "./featuredTours.css";

function TopRatedSection() {
  const [places, setPlaces] = useState([]);

  useEffect(() => {
    djangoApi.get('/explore/top-rated/')
      .then(res => setPlaces(Array.isArray(res.data) ? res.data : res.data?.results || res.data?.places || []))
      .catch(err => console.error("Error fetching top rated:", err));
  }, []);

  if (places.length === 0) return null;

  return (
    <section className="ft_wrapper" style={{ marginTop: '40px' }}>
      <div className="ft_header">
        <div className="ft_leftHeader">
          <h2 className="ft_title">Top Rated Places</h2>
        </div>
      </div>
      <SliderSection title="" tours={places} />
    </section>
  );
}

export default TopRatedSection;
