import { useState, useRef, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { FaMapMarkerAlt, FaLayerGroup } from "react-icons/fa";
import { MdPlace } from "react-icons/md";
import djangoApi from "../services/djangoApi";

function Hero() {
  const navigate = useNavigate();

  const [destination, setDestination] = useState("");
  const [govId, setGovId] = useState("");
  const [type, setType] = useState("");
  const [area, setArea] = useState("");
  const [areaId, setAreaId] = useState("");

  const [openGov, setOpenGov] = useState(false);
  const [openType, setOpenType] = useState(false);
  const [openArea, setOpenArea] = useState(false);

  const [governorates, setGovernorates] = useState([]);
  const [areas, setAreas] = useState([]);

  const govRef = useRef();
  const typeRef = useRef();
  const areaRef = useRef();

  // Fetch governorates
  useEffect(() => {
    djangoApi.get('/explore/governorates/')
      .then(res => {
        setGovernorates(Array.isArray(res.data) ? res.data : res.data?.governorates || res.data?.results || []);
      })
      .catch(err => console.error("Error fetching governorates:", err));
  }, []);

  // Fetch areas dynamically
  useEffect(() => {
    if (govId && type) {
      djangoApi.get(`/explore/areas/?governorate_id=${govId}&type=${type}`)
        .then(res => {
          setAreas(Array.isArray(res.data) ? res.data : res.data?.areas || res.data?.results || []);
        })
        .catch(err => console.error("Error fetching areas:", err));
    } else {
      setAreas([]);
      setArea("");
      setAreaId("");
    }
  }, [govId, type]);

  const handleSearch = () => {
    const todayDate = new Date().toISOString().split('T')[0];
    const query = new URLSearchParams({
      governorate_id: govId,
      type,
      area_id: areaId,
      date: todayDate,
      page: 1,
    }).toString();

    navigate(`/results?${query}`);
  };

  // close on click outside
  useEffect(() => {
    const handler = (e) => {
      if (!govRef.current?.contains(e.target)) setOpenGov(false);
      if (!typeRef.current?.contains(e.target)) setOpenType(false);
      if (!areaRef.current?.contains(e.target)) setOpenArea(false);
    };
    document.addEventListener("mousedown", handler);
    return () => document.removeEventListener("mousedown", handler);
  }, []);

  return (
    <section className="hero">
           <video autoPlay loop muted playsInline className="video-bg">
        <source src="/video/bg.mp4" type="video/mp4" />
      </video>

      <div className="overlay"></div>

      <div className="hero-content">
        <p className="subtitle">OUR PACKAGES</p>
        <h1>
          Search your <span>Holiday</span>
        </h1>
      </div>

      <div className="search-box">

        <div className="search-row">

          {/* GOV */}
          <div className="input-group" ref={govRef}>
            <label><FaMapMarkerAlt /> Governorate</label>

            <div className="dropdown" onClick={() => setOpenGov(!openGov)}>
              {destination || "Select governorate"}
            </div>

            {openGov && (
              <div className="dropdown-menu">
                {governorates.map((g, i) => {
                  const govName = g.GovernorateName || g.name || g.Governorate_Name;
                  const gId = g.GovernorateID || g.id;
                  return (
                  <div
                    key={gId || i}
                    onClick={() => {
                      setDestination(govName);
                      setGovId(gId);
                      setType("");
                      setArea("");
                      setAreaId("");
                      setOpenGov(false);
                    }}
                  >
                    {govName}
                  </div>
                )})}
              </div>
            )}
          </div>

          {/* TYPE */}
          <div className="input-group" ref={typeRef}>
            <label><FaLayerGroup /> Type</label>

            <div
              className={`dropdown ${!govId ? "disabled" : ""}`}
              onClick={() => govId && setOpenType(!openType)}
            >
              {type || "Select type"}
            </div>

            {openType && (
              <div className="dropdown-menu">
                {["event", "place"].map((t, i) => (
                  <div
                    key={i}
                    onClick={() => {
                      setType(t);
                      setArea("");
                      setAreaId("");
                      setOpenType(false);
                    }}
                  >
                    {t}
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* AREA */}
          <div className="input-group" ref={areaRef}>
            <label><MdPlace /> Area</label>

            <div
              className={`dropdown ${!type ? "disabled" : ""}`}
              onClick={() => type && setOpenArea(!openArea)}
            >
              {area || "Select area"}
            </div>

            {openArea && (
              <div className="dropdown-menu">
                {areas.length === 0 && <div style={{color: '#888'}}>No areas found</div>}
                {areas.map((a, i) => {
                  const areaName = a.Name || a.name || a.Area_Name;
                  const aId = a.AreaID || a.id;
                  return (
                  <div
                    key={aId || i}
                    onClick={() => {
                      setArea(areaName);
                      setAreaId(aId);
                      setOpenArea(false);
                    }}
                  >
                    {areaName}
                  </div>
                )})}
              </div>
            )}
          </div>

        </div>

        <button
          className="filter-btn"
          onClick={handleSearch}
          disabled={!govId || !type || !areaId}
        >
          SEARCH
        </button>

      </div>

      {/* CSS */}
      <style>{`

        .search-box {
          backdrop-filter: blur(15px);
          background: rgba(255,255,255,0.15);
          padding: 30px;
          border-radius: 20px;
          margin-top: 3rem;
        }

        .search-row {
          display: flex;
          gap: 20px;
        }

        .input-group {
          flex: 1;
          position: relative;
        }

        .dropdown {
          background: #fff;
          color: #1a1a1a !important;
          padding: 14px;
          border-radius: 12px;
          cursor: pointer;
          user-select: none;
        }

        .dropdown.disabled {
          background: #ddd;
          cursor: not-allowed;
        }

        .dropdown-menu {
          position: absolute;
          top: 100%;
          left: 0;
          right: 0;
          background: #fff;
          border-radius: 12px;
          margin-top: 5px;
          max-height: 200px;
          overflow-y: auto;
          box-shadow: 0 10px 25px rgba(0,0,0,0.2);
          z-index: 999;
        }

        .dropdown-menu div {
          padding: 10px;
          cursor: pointer;
          color: #1a1a1a !important;
        }

        .dropdown-menu div:hover {
          background: #f3f3f3;
        }

        .filter-btn {
          margin-top: 25px;
          width: 100%;
          padding: 15px;
          border: none;
          border-radius: 15px;
          background: linear-gradient(40deg, #D0872E, #d0872ec1);
          color: #fff;
          cursor: pointer;
        }
        
        .filter-btn:disabled {
          background: #ccc;
          cursor: not-allowed;
        }

        /* Force native select and options to have dark text just in case */
        .search-box select,
        .search-box select option {
          color: #1a1a2e !important;
          background-color: #ffffff !important;
        }

      `}</style>

    </section>
  );
}

export default Hero;