import { useState, useEffect } from "react";
import Navbar from "../components/Navbar";
import Hero from "../components/Hero";
import WhySection from "../components/WhySection";
import AboutSection from "../components/AboutSection";
import Whychooseus from "../components/Whychooseus";
import FeaturedToursSection, { SliderSection } from "../components/FeaturedToursSection";
import EventCard from "../components/EventCard";
import ExperiencesSection from "../components/ExperiencesSection";
import Testimonials from "../components/Testimonials";
import Footer from "../components/Footer";
import ChatWidget from "../components/ChatWidget";
import Signup from "../components/Signup";
import OtpModal from "../components/OtpModal";
import TravelHero from "../components/TravelHero";
import TopRatedSection from "../components/TopRatedSection";
import djangoApi from "../services/djangoApi";
import "../components/featuredTours.css";

function Home() {
  const [events, setEvents] = useState([]);
  const [isAuthenticated, setIsAuthenticated] = useState(
    () => !!localStorage.getItem("token")
  );

  // Re-check auth when localStorage changes (login/logout from other tabs
  // or when the same-tab custom "authChange" event fires from AuthModal/Navbar)
  useEffect(() => {
    const sync = () => setIsAuthenticated(!!localStorage.getItem("token"));

    window.addEventListener("storage", sync);
    window.addEventListener("authChange", sync);
    return () => {
      window.removeEventListener("storage", sync);
      window.removeEventListener("authChange", sync);
    };
  }, []);

  useEffect(() => {
    djangoApi.get('/explore/events/slider/')
      .then(response => {
        const data = response.data?.results || response.data;
        setEvents(Array.isArray(data) ? data : []);
        console.log("HOMEPAGE_EVENTS_DATA:", response.data);
      })
      .catch(err => console.error("Error fetching events in Home:", err));
  }, []);
  return (
    <>
      <Navbar />
      <Hero />
      <AboutSection />
      <WhySection />
      <Whychooseus />
      <TravelHero />
      <TopRatedSection />
      {isAuthenticated && <FeaturedToursSection />}
      {events && events.length > 0 && (
        <section className="ft_wrapper">
          <div className="ft_header">
            <div className="ft_leftHeader">
              <h2 className="ft_title">Upcoming Events</h2>
            </div>
          </div>
          <SliderSection title="" tours={events} CardComponent={EventCard} />
        </section>
      )}
      <ExperiencesSection />
      <Testimonials />
      <ChatWidget />
      <Footer />



    </>
  );
}

export default Home;
