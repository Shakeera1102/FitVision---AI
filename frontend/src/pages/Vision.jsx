import { useRef, useState } from "react";
import { analyzeVision, cacheSet } from "../services/api.js";
import LiveCamera from "../components/LiveCamera";

const exercises = [
  { id: "pushup", label: "Pushup" },
  { id: "squat", label: "Squat" },
  { id: "lunge", label: "Lunge" },
  { id: "bicep_curl", label: "Bicep Curl" },
];

export default function Vision() {
  const [mode, setMode] = useState("upload");
  const [exercise, setExercise] = useState("pushup");
  const [file, setFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState("");
  const inputRef = useRef(null);

  const onFile = (f) => {
    if (!f) return;
    setFile(f);
    setPreviewUrl(URL.createObjectURL(f));
    setResult(null);
  };

  const analyze = async () => {
    if (!file) { setErr("Please select a video file."); return; }
    setErr(""); setLoading(true);
    try {
      const fd = new FormData();
      fd.append("exercise", exercise);
      fd.append("video", file);
      // Try multipart first; if backend expects JSON path, fallback.
      const res = await fetch((import.meta.env.VITE_API_URL || "http://127.0.0.1:8000") + "/api/vision/analyze", {
        method: "POST",
        body: fd,
      });
      if (!res.ok) throw new Error(`Request failed: ${res.status}`);
      const data = await res.json();

      setResult(data.result);
      cacheSet("fitvision_vision_last", data.result);
    } catch (e) {
      setErr(e.message || "Analysis failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <div className="page-head">
        <h1 className="page-title">Computer Vision Analysis</h1>
        <p className="page-sub">Upload an exercise video — MediaPipe will count reps and grade your form.</p>
      </div>
      <div style={{ marginBottom: 20 }}>
        <button
          className={`btn ${mode === "upload" ? "btn-primary" : "btn-ghost"}`}
          onClick={() => setMode("upload")}
        >
          Upload Video
        </button>

        <button
          className={`btn ${mode === "live" ? "btn-primary" : "btn-ghost"}`}
          onClick={() => setMode("live")}
          style={{ marginLeft: 10 }}
        >
          Live Camera
        </button>
      </div>

      {err && <div className="alert">{err}</div>}

      {
        mode === "live" ? (
          <LiveCamera />
        ) : (
          <div className="vision-grid">
            <div>
              <div className="field" style={{ marginBottom: 16 }}>
                <label>Exercise</label>
                <select value={exercise} onChange={(e) => setExercise(e.target.value)}>
                  {exercises.map((e) => <option key={e.id} value={e.id}>{e.label}</option>)}
                </select>
              </div>

              <div
                className={"upload-zone" + (file ? " has-file" : "")}
                onClick={() => inputRef.current?.click()}
                onDragOver={(e) => e.preventDefault()}
                onDrop={(e) => { e.preventDefault(); onFile(e.dataTransfer.files?.[0]); }}
              >
                <input ref={inputRef} type="file" accept="video/*" hidden onChange={(e) => onFile(e.target.files?.[0])} />
                {file ? (
                  <div>
                    <div style={{ fontWeight: 700 }}>{file.name}</div>
                    <div style={{ color: "var(--muted)", fontSize: 13, marginTop: 6 }}>{(file.size / 1024 / 1024).toFixed(2)} MB · Click to change</div>
                  </div>
                ) : (
                  <div>
                    <div style={{ fontSize: 36, marginBottom: 8 }}>🎥</div>
                    <div style={{ fontWeight: 700 }}>Drop video here or click to upload</div>
                    <div style={{ color: "var(--muted)", fontSize: 13, marginTop: 6 }}>MP4, MOV, WebM</div>
                  </div>
                )}
              </div>

              {previewUrl && (
                <video src={previewUrl} controls style={{ width: "100%", marginTop: 14, borderRadius: 12, border: "1px solid var(--border)" }} />
              )}

              <button className="btn btn-primary" onClick={analyze} disabled={loading || !file} style={{ marginTop: 16, width: "100%" }}>
                {loading ? <><span className="loader" /> Analyzing...</> : "Analyze with AI Vision"}
              </button>
            </div>

            <div className="card-glow">
              <h3 style={{ marginTop: 0 }}>Analysis Result</h3>
              {!result ? (
                <p style={{ color: "var(--muted)" }}>Upload a video and click analyze to see your form feedback.</p>
              ) : (
                <div>
                  <div className="result-row"><span className="k">Exercise</span><span className="v" style={{ textTransform: "capitalize" }}>{result.exercise}</span></div>
                  <div className="result-row"><span className="k">Total Reps</span><span className="v">{result.reps ?? "—"}</span></div>
                  <div className="result-row"><span className="k">Good Reps</span><span className="v" style={{ color: "var(--primary)" }}>{result.good_reps ?? "—"}</span></div>
                  <div className="result-row"><span className="k">Bad Reps</span><span className="v" style={{ color: "var(--danger)" }}>{result.bad_reps ?? "—"}</span></div>
                  {result.average_depth !== undefined && <div className="result-row"><span className="k">Average Depth</span><span className="v">{result.average_depth}°</span></div>}
                  <div className="result-row"><span className="k">Score</span><span className="v">{result.score ?? "—"} / 10</span></div>
                  {result.feedback && (
                    <div className="alert info" style={{ marginTop: 16 }}>💡 {result.feedback}</div>
                  )}
                </div>
              )}
            </div>
          </div>
        )
      }
    </div>
  );
}
