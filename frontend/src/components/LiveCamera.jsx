import { useRef, useState } from "react";

export default function LiveCamera() {
    const [reps, setReps] = useState(0);
    const [goodReps, setGoodReps] = useState(0);
    const [badReps, setBadReps] = useState(0);
    const [depth, setDepth] = useState(0);
    const [stage, setStage] = useState("UP");
    const [feedback, setFeedback] = useState("Waiting...");
    const videoRef = useRef(null);
    const streamRef = useRef(null);


    const [running, setRunning] = useState(false);
    const [paused, setPaused] = useState(false);

    const canvasRef = useRef(null);
    const [exercise, setExercise] = useState("pushup");
    const mediaRecorderRef = useRef(null);
    const recordedChunksRef = useRef([]);
    const [recordedVideo, setRecordedVideo] = useState(null);

    const [session, setSession] = useState(null);
    const startCamera = async () => {
        setSession(null);

        setReps(0);
        setGoodReps(0);
        setBadReps(0);
        setDepth(0);

        setStage("UP");
        setFeedback("Starting...");

        if (!exercise) {
            alert("Please select exercise first");
            return;
        }

        try {

            const stream =
                await navigator.mediaDevices.getUserMedia({
                    video: true
                });

            streamRef.current = stream;
            videoRef.current.srcObject = stream;

            setRunning(true);
            setPaused(false);

            setFeedback("Starting in 3 seconds...");

            setTimeout(() => {

                setFeedback("Tracking started");

                startLiveTracking();

            }, 3000);

        } catch (err) {
            console.error(err);
        }
    };


    const pauseCamera = () => {

        if (!streamRef.current) return;

        streamRef.current
            .getVideoTracks()
            .forEach(track => track.enabled = false);

        clearInterval(intervalRef.current);

        setPaused(true);
    };
    const intervalRef = useRef(null);

    const startLiveTracking = () => {
        clearInterval(intervalRef.current);

        intervalRef.current = setInterval(async () => {

            if (!videoRef.current || !canvasRef.current) return;

            const canvas = canvasRef.current;
            const ctx = canvas.getContext("2d");

            ctx.drawImage(
                videoRef.current,
                0,
                0,
                canvas.width,
                canvas.height
            );

            const image = canvas.toDataURL("image/jpeg");

            const res = await fetch(
                "http://127.0.0.1:8000/api/vision/live-frame",
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        image,
                        exercise
                    })
                }
            );

            const data = await res.json();

            setReps(data.reps);
            setStage(data.stage);

        }, 500);
    };

    const resumeCamera = () => {

        if (!streamRef.current) return;

        streamRef.current
            .getVideoTracks()
            .forEach(track => track.enabled = true);

        startLiveTracking();

        setPaused(false);
    };
    const stopCamera = () => {

        if (!streamRef.current) return;

        streamRef.current.getTracks().forEach(track => {
            track.stop();
        });

        clearInterval(intervalRef.current);

        videoRef.current.srcObject = null;

        setRunning(false);
        setPaused(false);

        setSession({
            exercise,
            reps,
            goodReps,
            badReps,
            depth,
            feedback
        });

    };

    return (
        <div className="card-glow">

            <h2>Live Camera</h2>

            <div style={{ marginBottom: 20 }}>

                <label>Select Exercise</label>

                <select
                    value={exercise}
                    onChange={(e) => setExercise(e.target.value)}
                >
                    <option value="">Choose Exercise</option>
                    <option value="pushup">Pushup</option>
                    <option value="squat">Squat</option>
                    <option value="lunge">Lunge</option>
                    <option value="bicep_curl">Bicep Curl</option>
                </select>

            </div>

            <div style={{ marginBottom: 20 }}>
                <button
                    className="btn btn-primary"
                    onClick={startCamera}
                    disabled={running}
                >
                    Start
                </button>
                <button
                    className="btn btn-ghost"
                    onClick={pauseCamera}
                    disabled={!running || paused}
                    style={{ marginLeft: 10 }}
                >
                    Pause
                </button>

                <button
                    className="btn btn-ghost"
                    onClick={resumeCamera}
                    disabled={!paused}
                    style={{ marginLeft: 10 }}
                >
                    Continue
                </button>

                <button
                    className="btn btn-ghost"
                    onClick={stopCamera}
                    disabled={!running}
                    style={{ marginLeft: 10 }}
                >
                    Stop
                </button>
            </div>

            <video
                ref={videoRef}
                autoPlay
                playsInline
                muted
                style={{
                    marginLeft: "100px",
                    width: "80%",
                    height: "500px",
                    transform: "scaleX(-1)",
                    objectFit: "cover",
                    borderRadius: "12px",
                    border: "1px solid var(--border)"
                }}
            />

            <canvas
                ref={canvasRef}
                width={640}
                height={480}
                style={{ display: "none" }}
            />
            <div
                style={{
                    marginTop: "20px",
                    padding: "20px",
                    borderRadius: "12px",
                    background: "#111827"
                }}
            >
                <h3>Live Analysis</h3>

                <p><strong>Exercise:</strong> {exercise}</p>
                <p><strong>Reps:</strong> {reps}</p>
                <p><strong>Good Reps:</strong> {goodReps}</p>
                <p><strong>Bad Reps:</strong> {badReps}</p>
                <p><strong>Stage:</strong> {stage}</p>
                <p><strong>Depth:</strong> {depth}°</p>
                <p><strong>Feedback:</strong> {feedback}</p>
            </div>

            {session && (
                <div
                    style={{
                        marginTop: "20px",
                        padding: "20px",
                        borderRadius: "12px",
                        background: "#111827"
                    }}
                >
                    <h3>Workout Summary</h3>

                    <p><strong>Exercise:</strong> {session.exercise}</p>
                    <p><strong>Total Reps:</strong> {session.reps}</p>
                    <p><strong>Good Reps:</strong> {session.goodReps}</p>
                    <p><strong>Bad Reps:</strong> {session.badReps}</p>
                    <p><strong>Depth:</strong> {session.depth}</p>
                    <p><strong>Feedback:</strong> {session.feedback}</p>
                </div>
            )}

            {recordedVideo && (
                <div style={{ marginTop: 20 }}>
                    <h3>Recorded Session</h3>

                    <video
                        src={recordedVideo}
                        controls
                        width="100%"
                    />
                </div>
            )}

        </div>
    );
}