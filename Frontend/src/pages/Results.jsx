import { useEffect, useState } from "react";
import { useSearchParams, useNavigate } from "react-router-dom";
import Navbar from "../components/Navbar"; 
import "../styles/results.css";
import Footer from "../components/Footer";
import djangoApi from "../services/djangoApi";

function Results() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();

  const govId = searchParams.get("governorate_id") || "";
  const type = searchParams.get("type") || "";
  const areaId = searchParams.get("area_id") || "";
  const date = searchParams.get("date") || "";
  const q = searchParams.get("q") || "";
  const currentPage = Number(searchParams.get("page")) || 1;

  const itemsPerPage = 6;

  const [packages, setPackages] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    setLoading(true);
    setError(null);

    const params = new URLSearchParams();
    if (govId) params.append("governorate_id", govId);
    if (type) params.append("type", type);
    if (areaId) params.append("area_id", areaId);
    if (date) params.append("date", date);
    if (q) params.append("q", q);

    // CRITICAL: Trailing slash before query parameters
    djangoApi.get(`/explore/search/?${params.toString()}`)
      .then(res => {
        const data = Array.isArray(res.data) ? res.data : res.data?.results || res.data?.places || res.data?.events || [];
        setPackages(data);
      })
      .catch(err => {
        console.error("Search Error:", err);
        setError("Failed to load results. Please try again later.");
      })
      .finally(() => {
        setLoading(false);
      });
  }, [govId, type, areaId, date, q]);

  const totalPages = Math.ceil(packages.length / itemsPerPage);
  const startIndex = (currentPage - 1) * itemsPerPage;
  const currentItems = packages.slice(
    startIndex,
    startIndex + itemsPerPage
  );

  const changePage = (page) => {
    const query = new URLSearchParams({
      ...(govId && { governorate_id: govId }),
      ...(type && { type }),
      ...(areaId && { area_id: areaId }),
      ...(date && { date }),
      ...(q && { q }),
      page,
    }).toString();

    navigate(`/results?${query}`);
  };

  const goToDetails = (id, itemType) => {
    const query = itemType ? `?type=${itemType}` : '';
    navigate(`/details/${id}${query}`);
  };

  return (
    <>
      <Navbar /> 

      <div className="results-page">
        <h1 className="results-title">Search Results</h1>

        {error && <div className="error-box">{error}</div>}

        {loading ? (
          <div className="results-grid">
            {Array.from({ length: 4 }).map((_, i) => (
              <div key={i} className="skeleton-card"></div>
            ))}
          </div>
        ) : currentItems.length === 0 ? (
          <p className="no-results">No results found for your search criteria.</p>
        ) : (
          <>
            <div className="results-grid">
              {currentItems.map((item, idx) => {
                const name = item.Name || item.place_name || item.event_name || item.title || item.name || "Unknown";
                const fallbackImage = "https://images.unsplash.com/photo-1587974928442-77dc3e0dba72";
                const thumbnail = item.thumbnail || item.place_thumbnail || item.event_thumbnail || item.image || fallbackImage;
                const address = item.address || item.place_address || item.event_address || item.location;
                const category = item.categories?.[0] || 'General';
                const startDate = item.StartDate || item.start_date;
                const id = item.PlaceID || item.EventID || item.place_id || item.event_id || item.id || idx;
                
                const isEvent = !!item.EventID || !!item.StartDate || type === 'event';

                return (
                  <div key={id} className="package-card">
                    <img src={thumbnail} alt={name} onError={(e) => e.currentTarget.src = fallbackImage} />

                    <div className="card-body">
                      <div className="card-top">
                        <div style={{ flex: 1 }}>
                          <h3 style={{ fontSize: '1.2rem', marginBottom: '8px' }}>{name}</h3>
                          {address && <p className="location" style={{ marginBottom: '4px' }}>{address}</p>}
                          <span style={{background: 'rgba(208, 135, 46, 0.1)', color: '#D0872E', padding: '4px 8px', borderRadius: '4px', fontSize: '12px', display: 'inline-block', marginBottom: '4px'}}>
                            {category}
                          </span>
                          {isEvent && startDate && (
                            <p style={{fontSize: '13px', color: '#666', marginTop: '6px'}}>
                              <strong>Start:</strong> {startDate}
                            </p>
                          )}
                        </div>

                        <button
                          className="details-btn"
                          onClick={() => goToDetails(id, isEvent ? 'event' : 'place')}
                          style={{ alignSelf: 'flex-start' }}
                        >
                          Details
                        </button>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>

            {totalPages > 1 && (
              <div className="pagination">
                {Array.from({ length: totalPages }, (_, i) => (
                  <button
                    key={i}
                    onClick={() => changePage(i + 1)}
                    className={
                      currentPage === i + 1 ? "active" : ""
                    }
                  >
                    {i + 1}
                  </button>
                ))}
              </div>
            )}
          </>
        )}
      </div>
      <Footer />
    </>
  );
}

export default Results;