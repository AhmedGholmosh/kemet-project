import React from "react";
import { useNavigate } from "react-router-dom";
import "./TravelHero.css";
import heroImg from "../assets/5.jpg";

const TravelHero = () => {
  const navigate = useNavigate();

  // جاهز للباك اند
  const heroData = {
    subtitle: "Make Meet Happiness.",
    title: `Travel isn’t a 
luxury, it’s a way of 
life!`,
    buttonText: "Travel Together",
    backgroundImage: heroImg,
  };

  return (
    <section
      className="travel-hero"
      style={{
        backgroundImage: `url(${heroData.backgroundImage})`,
      }}
    >
      <div className="travel-overlay"></div>

      <div className="travel-content">
        <span className="travel-sub">{heroData.subtitle}</span>

        <h1 className="travel-title1">
          {heroData.title.split("\n").map((line, i) => (
            <React.Fragment key={i}>
              {line}
              <br />
            </React.Fragment>
          ))}
        </h1>

        <button 
          className="travel-btn"
          onClick={() => navigate('/tours')}
        >
          {heroData.buttonText}
        </button>
      </div>
    </section>
  );
};

export default TravelHero;