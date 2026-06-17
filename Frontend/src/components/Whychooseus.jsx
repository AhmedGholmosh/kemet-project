import "./whychooseus.css";
import { FaFlag, FaMapMarkerAlt, FaDirections, FaCompass } from "react-icons/fa";

function WhySection() {
  return (
    <section className="why-section">

      <p className="since">Since 1951</p>

      <h2 className="main-title">Why Kemet Travels</h2>

      <p className="description">
        Kemet Travels provides one-stop-shop for all your travel needs,
        including tours & packages, booking flights, accommodations, and activities.
      </p>

      <div className="cards">

        <div className="card">
          <div className="icon">
            <FaFlag />
          </div>
          <h3>Tell Us What<br />You Want To Do</h3>
          <p>
            Let us know your dream holiday, group tour, customize package.
          </p>
        </div>

        <div className="card">
          <div className="icon">
            <FaMapMarkerAlt />
          </div>
          <h3>Share Your<br />Travel Locations</h3>
          <p>
            Let us know about your preferred travel destinations.
          </p>
        </div>

        <div className="card">
          <div className="icon">
            <FaDirections />
          </div>
          <h3>Share Your<br />Travel Preference</h3>
          <p>
            Do you need a luxury travel, an adventure trip or family holiday?
          </p>
        </div>

        <div className="card">
          <div className="icon">
            <FaCompass />
          </div>
          <h3>Here 100%<br />Trusted Tour Agency</h3>
          <p>
            Most trusted agency since 1951.
          </p>
        </div>

      </div>

    </section>
  );
}

export default WhySection;