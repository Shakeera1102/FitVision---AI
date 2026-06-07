import { useMemo } from "react";
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import { cacheGet, loadProfile } from "../services/api.js";

function computeBMI(p) {
  if (!p?.height || !p?.weight) return null;
  const h = p.height / 100;
  return +(p.weight / (h * h)).toFixed(1);
}

function healthScore({ bmi, vision, workoutDays }) {
  let s = 50;
  if (bmi) s += bmi >= 18.5 && bmi <= 24.9 ? 20 : 5;
  if (vision) s += Math.min(20, vision * 2);
  if (workoutDays) s += Math.min(10, workoutDays);
  return Math.min(100, Math.round(s));
}

const weightTrend = [
  { d: "W1", w: 78 }, { d: "W2", w: 77.4 }, { d: "W3", w: 76.9 },
  { d: "W4", w: 76.1 }, { d: "W5", w: 75.6 }, { d: "W6", w: 74.8 },
];
const visionHistory = [
  { d: "Mon", score: 6 }, { d: "Tue", score: 7 }, { d: "Wed", score: 7 },
  { d: "Thu", score: 8 }, { d: "Fri", score: 8 }, { d: "Sat", score: 9 },
];

export default function Dashboard() {
  const profile = loadProfile();
  const workout = cacheGet("fitvision_workout");
  const vision = cacheGet("fitvision_vision_last");

  const bmi = useMemo(() => computeBMI(profile) ?? workout?.bmi, [profile, workout]);
  const score = useMemo(() => healthScore({
    bmi, vision: vision?.score, workoutDays: workout?.workout_plan?.length,
  }), [bmi, vision, workout]);

  return (
    <div>
      <div className="page-head">
        <h1 className="page-title">Fitness Dashboard</h1>
        <p className="page-sub">Your composite health intelligence at a glance.</p>
      </div>

      <div className="stats">
        <div className="stat">
          <div className="label">Health Score</div>
          <div className="value" style={{ background: "var(--grad)", WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent" }}>{score}</div>
          <div className="delta">+{Math.max(0, score - 60)} this week</div>
        </div>
        <div className="stat"><div className="label">BMI</div><div className="value">{bmi || "—"}</div></div>
        <div className="stat"><div className="label">Target Calories</div><div className="value">{workout?.calories || "—"}</div></div>
        <div className="stat"><div className="label">Last Vision Score</div><div className="value">{vision?.score ?? "—"}</div></div>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16 }}>
        <div className="card">
          <h3 style={{ marginTop: 0 }}>Weight Progress</h3>
          <ResponsiveContainer width="100%" height={240}>
            <LineChart data={weightTrend}>
              <CartesianGrid strokeDasharray="3 3" stroke="#243049" />
              <XAxis dataKey="d" stroke="#8a94b2" />
              <YAxis stroke="#8a94b2" domain={["dataMin - 1", "dataMax + 1"]} />
              <Tooltip contentStyle={{ background: "#131a2d", border: "1px solid #243049", borderRadius: 8 }} />
              <Line type="monotone" dataKey="w" stroke="#00e0a4" strokeWidth={3} dot={{ fill: "#00e0a4" }} />
            </LineChart>
          </ResponsiveContainer>
        </div>
        <div className="card">
          <h3 style={{ marginTop: 0 }}>Vision Form Score</h3>
          <ResponsiveContainer width="100%" height={240}>
            <BarChart data={visionHistory}>
              <CartesianGrid strokeDasharray="3 3" stroke="#243049" />
              <XAxis dataKey="d" stroke="#8a94b2" />
              <YAxis stroke="#8a94b2" domain={[0, 10]} />
              <Tooltip contentStyle={{ background: "#131a2d", border: "1px solid #243049", borderRadius: 8 }} />
              <Bar dataKey="score" fill="url(#g1)" radius={[6, 6, 0, 0]} />
              <defs>
                <linearGradient id="g1" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#00e0a4" />
                  <stop offset="100%" stopColor="#00b3ff" />
                </linearGradient>
              </defs>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {workout?.workout_plan && (
        <div className="card" style={{ marginTop: 16 }}>
          <h3 style={{ marginTop: 0 }}>This Week's Plan</h3>
          <div className="day-grid">
            {workout.workout_plan.slice(0, 4).map((d, i) => (
              <div className="day" key={i}>
                <h4>{d.day || `Day ${i + 1}`} <span className="day-tag">{d.focus || "Workout"}</span></h4>
                <ul>{(d.exercises || []).slice(0, 4).map((ex, j) => (
                  <li key={j}>{typeof ex === "string" ? ex : ex.name || ex.exercise}</li>
                ))}</ul>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
