import logo from "../assets/logo.png";
import { useState, useEffect } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  FaHome,
  FaHeart,
  FaShoppingCart,
  FaUser,
  FaSearch,
  FaHSquare,
  FaSignOutAlt
} from "react-icons/fa";
import { FaBlog } from "react-icons/fa6";
import "./navbar.css";
import AuthModal from "./AuthModal";
import SignupModal from "./Signup";

function Navbar() {
  const [showSearch, setShowSearch] = useState(false);
  const [showAuth, setShowAuth]     = useState(false);
  const [showSignup, setShowSignup] = useState(false);
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");
  const navigate = useNavigate();

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      navigate(`/results?q=${encodeURIComponent(searchQuery)}`);
      setShowSearch(false);
    }
  };

  // Read token on mount
  useEffect(() => {
    const token = localStorage.getItem("token");
    setIsLoggedIn(!!token);
  }, []);

  // Listen for the custom event dispatched by AuthModal's REGISTER button
  useEffect(() => {
    const handler = () => {
      setShowAuth(false);
      setShowSignup(true);
    };
    window.addEventListener("open-signup", handler);
    return () => window.removeEventListener("open-signup", handler);
  }, []);

  // Logout — clear all auth keys
  const handleLogout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("refresh_token");
    localStorage.removeItem("user_id");
    localStorage.removeItem("username");
    setIsLoggedIn(false);
    window.location.reload();
  };

  return (
    <>
      <header className="header">
        <div className="header-1">
          <Link to="/" className="logo">
            <img src={logo} alt="Mkanak Logo" className="logo-img" />
          </Link>

          <form className={`search-form ${showSearch ? "active" : ""}`} onSubmit={handleSearchSubmit}>
            <input 
              type="search" 
              placeholder="SEARCH HERE..." 
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
            <button type="submit" style={{background: 'none', border: 'none', cursor: 'pointer', outline: 'none'}} className="icon-btn hh">
              <FaSearch />
            </button>
          </form>

          <div className="icons">
            <div
              id="search-btn"
              className="icon-btn"
              onClick={() => setShowSearch(!showSearch)}
            >
              <FaSearch />
            </div>

            <div className="icon-btn">
               {/* ده الكود الصح في الـ Navbar */}
<Link to="/profile#favorites" className="icon-btn">
  <FaHeart />
</Link>
              
            </div>

            {/* 👇 الجزء الوحيد اللي اتغير */}
            {!isLoggedIn ? (
              <div
                id="login-btn"
                className="icon-btn"
                onClick={() => setShowAuth(true)}
              >
                <FaUser />
              </div>
            ) : (
              <>
                <Link to="/profile" className="icon-btn">
                  <FaUser />
                </Link>

                <div
                  className="icon-btn"
                  onClick={handleLogout}
                >
                  <FaSignOutAlt />
                </div>
              </>
            )}
          </div>
        </div>

   <div className="header-2">
  <nav className="navbar">
    <Link to="/" onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}>HOME</Link>
    
    <a href="/#about">About us</a>
    <a href="/#top-rated">Top Rated</a>
    <a href="/#suggested">Suggested</a>
    <a href="/#events">Events</a>
  </nav>
</div>
      </header>

      {/* 👇 bottom navbar زي ما هو بدون تغيير */}
      <div className="bottom-navbar">
        <Link to="/"><FaHome /></Link>
        <Link to="/"><FaBlog /></Link>
        <Link to="/"><FaHSquare /></Link>

        
          <div onClick={() => setShowAuth(true)}>
            <FaShoppingCart />
          </div>

      </div>

      {showAuth && <AuthModal close={() => setShowAuth(false)} />}
      {showSignup && <SignupModal close={() => setShowSignup(false)} />}
    </>
  );
}

export default Navbar;