# FitVision AI — Frontend

React + Vite frontend for the **FitVision AI** platform (AI Workouts, Diets, Computer Vision Form Analysis, AI Coach).

## Setup

```bash
npm install
cp .env.example .env   # edit VITE_API_URL if your FastAPI backend runs elsewhere
npm run dev
```

Default backend URL: `http://127.0.0.1:8000`

## Pages

- `/` Home — Landing page
- `/profile` Profile setup
- `/workout` AI Workout plan
- `/diet` AI Diet plan
- `/vision` Computer Vision exercise analysis
- `/dashboard` Health analytics
- `/coach` AI Coach chat

## Backend Endpoints Used

- `POST /api/workout/generate-workout`
- `POST /api/diet/generate-diet`
- `POST /api/vision/analyze`
- `POST /api/coach/ask` (optional)
- `GET  /api/dashboard/summary` (optional)

The app stores the profile in `localStorage` so all pages can use it.
