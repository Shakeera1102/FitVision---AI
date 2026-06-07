import { Routes, Route } from "react-router-dom";
import Navbar from "./components/Navbar.jsx";
import Footer from "./components/Footer.jsx";
import Home from "./pages/Home.jsx";
import Profile from "./pages/Profile.jsx";
import Workout from "./pages/Workout.jsx";
import Diet from "./pages/Diet.jsx";
import Vision from "./pages/Vision.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import Coach from "./pages/Coach.jsx";

export default function App() {
  return (
    <div className="app-shell">
      <Navbar />
      <main className="app-main">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/profile" element={<Profile />} />
          <Route path="/workout" element={<Workout />} />
          <Route path="/diet" element={<Diet />} />
          <Route path="/vision" element={<Vision />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/coach" element={<Coach />} />
        </Routes>
      </main>
      <Footer />
    </div>
  );
}
