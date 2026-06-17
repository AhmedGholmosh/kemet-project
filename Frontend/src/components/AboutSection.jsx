import React from "react";
import { FaGlobeAfrica, FaLayerGroup } from "react-icons/fa";
import "./aboutSection.css";
import { useNavigate } from "react-router-dom";
export default function AboutSection() {
  const navigate = useNavigate();
  return (
    <section className="abt-wrapper">
      <div className="abt-container">

        <div className="abt-left">

          <span className="abt-subtitle">About us</span>

          <h2 className="abt-title">
            Planning a trip should be very
            <br />
            exciting adventure
          </h2>

          <p className="abt-description">
            We're dedicated to offering exceptional value for your travel
            investment. Our relationships with trusted travel partners
          </p>

          <div className="abt-feature">
            <div className="abt-icon-circle">
              <FaGlobeAfrica />
            </div>
            <div>
              <h4 className="abt-feature-title">International Tours</h4>
              <p className="abt-feature-text">
                Our team of travel professional brings a wealth of knowledge
                and expertise to the table.
              </p>
            </div>
          </div>

          <div className="abt-feature">
            <div className="abt-icon-circle">
              <FaLayerGroup />
            </div>
            <div>
              <h4 className="abt-feature-title">Multiple Options to Choose</h4>
              <p className="abt-feature-text">
                Planning trip should be an exciting adventure, not stressful
                ordeal. Let us handle the logistics
              </p>
            </div>
          </div>
  <button onClick={() => navigate('/journey-planner')} className="abt-btn">
  Plan Your Journey
</button>
        </div>
    
        <div className="abt-right">
          <div className="abt-img abt-img-main">
            <img src="/images/5.jpg" alt="" />
          </div>

          <div className="abt-img abt-img-top">
            <img src="/images/4.jpg" alt="" />
          </div>

          <div className="abt-img abt-img-bottom">
            <img src="/images/3.jpg" alt="" />
          </div>
        </div>

      </div>
    </section>
  );
}