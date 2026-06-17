import { BrowserRouter, Routes, Route } from "react-router-dom";
import Home from "./pages/Home";
import Results from "./pages/Results";
import Profile from "./pages/Profile";
import ProtectedRoute from "./routes/ProtectedRoute";
import Details from "./pages/Details";
import JourneyPage from "./components/JourneyPage";
import JourneyPlanner from "./components/JourneyPlanner";
import FamousPeopleSlider from "./components/CelebritiesSlider";
import FeaturedToursSection from "./components/group";
import "./App.css";

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/results" element={<Results />} />
        <Route path="/details/:id" element={<Details />} />
        <Route path="/journey-result" element={<JourneyPage />} />
        <Route path="/journey-planner" element={<JourneyPlanner />} />
        <Route path="/community" element={<FamousPeopleSlider />} />
        <Route path="/tours" element={<FeaturedToursSection />} />

        {/* 🔒 Protected Profile Routes */}
        <Route
          path="/profile"
          element={
            <ProtectedRoute>
              <Profile />
            </ProtectedRoute>
          }
        />
        <Route
          path="/profile/:id"
          element={
            <ProtectedRoute>
              <Profile />
            </ProtectedRoute>
          }
        />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
