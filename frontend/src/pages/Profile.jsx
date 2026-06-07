import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { saveProfile, loadProfile, generateWorkout, cacheSet } from "../services/api.js";

const empty = {
  name: "", age: 25, gender: "male",
  height: 175, weight: 70,
  goal: "fat_loss", activity_level: "moderate",
  workout_location: "gym",
};

export default function Profile() {
  const nav = useNavigate();
  const [form, setForm] = useState(loadProfile() || empty);
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState("");

  const update = (k, v) => setForm((f) => ({ ...f, [k]: v }));

  const submit = async (e) => {
    e.preventDefault();
    setErr("");
    setLoading(true);
    saveProfile(form);
    try {
      const data = await generateWorkout(form);
      cacheSet("fitvision_workout", data);
      nav("/workout");
    } catch (e) {
      setErr(e?.response?.data?.detail || e.message || "Failed to generate plan. Make sure the backend is running.");
    } finally {
      setLoading(false);

    saveProfile(form);
    }
  };

  return (
    <div>
      <div className="page-head">
        <h1 className="page-title">Build Your Profile</h1>
        <p className="page-sub">We use this to compute BMI, target calories, and generate your AI plans.</p>
      </div>

      {err && <div className="alert">{err}</div>}

      <form className="card-glow" onSubmit={submit}>
        <div className="form-grid">
          <div className="field full">
            <label>Name</label>
            <input value={form.name} onChange={(e) => update("name", e.target.value)} placeholder="Jane Doe" required />
          </div>
          <div className="field">
            <label>Age</label>
            <input type="number" min="10" max="100" value={form.age} onChange={(e) => update("age", +e.target.value)} required />
          </div>
          <div className="field">
            <label>Gender</label>
            <select value={form.gender} onChange={(e) => update("gender", e.target.value)}>
              <option value="male">Male</option>
              <option value="female">Female</option>
              <option value="other">Other</option>
            </select>
          </div>
          <div className="field">
            <label>Height (cm)</label>
            <input type="number" min="100" max="230" value={form.height} onChange={(e) => update("height", +e.target.value)} required />
          </div>
          <div className="field">
            <label>Weight (kg)</label>
            <input type="number" min="30" max="250" value={form.weight} onChange={(e) => update("weight", +e.target.value)} required />
          </div>
          <div className="field">
            <label>Goal</label>
            <select value={form.goal} onChange={(e) => update("goal", e.target.value)}>
              <option value="fat_loss">Fat Loss</option>
              <option value="muscle_gain">Muscle Gain</option>
              <option value="maintenance">Maintenance</option>
              <option value="endurance">Endurance</option>
            </select>
          </div>
          <div className="field">
            <label>Activity Level</label>
            <select value={form.activity_level} onChange={(e) => update("activity_level", e.target.value)}>
              <option value="sedentary">Sedentary</option>
              <option value="light">Light</option>
              <option value="moderate">Moderate</option>
              <option value="active">Active</option>
              <option value="very_active">Very Active</option>
            </select>
          </div>
          <div className="field full">
            <label>Workout Location</label>
            <select value={form.workout_location} onChange={(e) => update("workout_location", e.target.value)}>
              <option value="gym">Gym</option>
              <option value="home">Home</option>
              <option value="outdoor">Outdoor</option>
            </select>
          </div>
        </div>

        <div style={{ marginTop: 24, display: "flex", gap: 12 }}>
          <button type="submit" className="btn btn-primary" disabled={loading}>
            {loading ? <><span className="loader" /> Generating...</> : "Generate My Plan →"}
          </button>
        </div>
      </form>
    </div>
  );
}
