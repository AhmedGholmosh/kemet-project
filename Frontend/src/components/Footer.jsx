import "./footer.css";
import { FaFacebookF, FaTwitter, FaInstagram, FaGlobe } from "react-icons/fa";

export default function Footer() {
  return (
    <footer className="footer">

      {/* ===== Subscribe Box ===== */}
      <div className="subscribe-wrapper">
        <div className="subscribe-box">
          <h2>
            Subscribe for latest update <br />
            about Travelling
          </h2>

          <div className="subscribe-form">
            <input type="email" placeholder="Email Address*" />
            <button>Subscribe →</button>
          </div>
        </div>
      </div>

      {/* ===== Footer Content ===== */}
      <div className="footer-container">

        {/* Logo + Info */}
        <div className="footer-col brand">
          <div className="logo">
            <img src="/logo.png" alt="Travic Logo" className="logo-img" />
            
          </div>

          <p>
            A wonderful serenity has taken possession
            of my entire soul, like these sweet mornings
            of spring which.
          </p>

          <p>info@support.com</p>
          <p>(+55) 123-456-7890</p>
        </div>

        {/* About */}
        <div className="footer-col">
          <h4>About</h4>
          <ul>
            <li>About Company</li>
            <li>Contact us</li>
            <li>Become Host</li>
            <li>Associations</li>
            <li>Media News</li>
            <li>Travel Guide</li>
          </ul>
        </div>

        {/* Cities */}
        <div className="footer-col">
          <h4>Top Cities</h4>
          <ul>
            <li>London</li>
            <li>Dubai</li>
            <li>California</li>
            <li>Tokyo</li>
            <li>Las Vegas</li>
            <li>New York City</li>
          </ul>
        </div>

        {/* Countries */}
        <div className="footer-col">
          <h4>Top Countries</h4>
          <ul>
            <li>United State</li>
            <li>Belgium</li>
            <li>Germany</li>
            <li>United Kingdom</li>
            <li>Mexico</li>
            <li>Argentina</li>
          </ul>
        </div>
      </div>

      {/* Bottom */}
      <div className="footer-bottom">
        <p>Copyright © 2026 Travic, Inc. All Rights Reserved</p>

        <div className="socials">
          <FaFacebookF />
          <FaTwitter />
          <FaInstagram />
          <FaGlobe />
        </div>
      </div>
    </footer>
  );
}