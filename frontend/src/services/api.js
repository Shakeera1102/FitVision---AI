import axios from "axios";

const baseURL = import.meta.env.VITE_API_URL ||"http://127.0.0.1:8000";

export const api = axios.create({
  baseURL,
  headers: { "Content-Type": "application/json" },
  timeout: 120000,
});

// Profile persistence
export const PROFILE_KEY = "fitvision_profile";
export const saveProfile = (p) => localStorage.setItem(PROFILE_KEY, JSON.stringify(p));
export const loadProfile = () => {
  try { return JSON.parse(localStorage.getItem(PROFILE_KEY) || "null"); }
  catch { return null; }
};

// Cache helpers
export const cacheSet = (k, v) => localStorage.setItem(k, JSON.stringify(v));
export const cacheGet = (k) => {
  try { return JSON.parse(localStorage.getItem(k) || "null"); } catch { return null; }
};

// API calls
export const generateWorkout = (profile) =>
  api.post("/api/workout/generate-workout", profile).then((r) => r.data);

export const generateDiet = (profile) =>
  api.post("/api/diet/generate-diet", profile).then((r) => r.data);

export const analyzeVision = (payload) =>
  api.post("/api/vision/analyze", payload).then((r) => r.data);

export const askCoach = (question, profile) =>
  api.post("/api/coach/ask", { question, profile }).then((r) => r.data);

export const fetchDashboard = () =>
  api.get("/api/dashboard/summary").then((r) => r.data);
