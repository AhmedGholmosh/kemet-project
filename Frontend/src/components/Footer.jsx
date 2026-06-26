import "./footer.css";
import { FaFacebookF, FaTwitter, FaInstagram, FaGlobe } from "react-icons/fa";

export default function Footer() {
  return (
    <footer className="footer">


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
        </div>

       {/* Quick Links */}
      <div className="footer-col">
        <h4>Quick Links</h4>
        <ul>
          <li>
            <a href="/" onClick={(e) => {
              if (window.location.pathname === "/") {
                e.preventDefault();
                window.scrollTo({ top: 0, behavior: "smooth" });
              }
            }}>
              Home
            </a>
          </li>
          <li><a href="/#about">About Us</a></li>
          <li><a href="/#top-rated">Top Rated</a></li>
          <li><a href="/#suggested">Suggested Tours</a></li>
        </ul>
      </div>

      {/* Explore Kemet */}
      <div className="footer-col">
        <h4>Explore Kemet</h4>
        <ul>
          
          <li><a href="/#events">Upcoming Events</a></li>
          <li><a href="/profile#history">Travel History</a></li>
          <li><a href="/profile#wishlist">Wish List</a></li>
          <li><a href="/profile#favorites">Favourites</a></li>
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