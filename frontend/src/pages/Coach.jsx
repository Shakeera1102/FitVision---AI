import { useEffect, useRef, useState } from "react";
import { askCoach, loadProfile } from "../services/api.js";

const suggestions = [
  "How can I improve my pushups?",
  "Best diet for fat loss?",
  "How much protein should I eat?",
  "How to fix squat depth?",
];

export default function Coach() {
  const [messages, setMessages] = useState([
    { role: "bot", text: "Hi! I'm your AI fitness coach. Ask me anything about your workouts, diet, or form." },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const scrollRef = useRef(null);

  useEffect(() => { scrollRef.current?.scrollTo({ top: 1e9, behavior: "smooth" }); }, [messages, loading]);

  const send = async (text) => {
    const q = (text ?? input).trim();
    if (!q) return;
    setInput("");
    setMessages((m) => [...m, { role: "user", text: q }]);
    setLoading(true);
    try {
      const res = await askCoach(q, loadProfile());
      const answer = res.answer || res.response || res.message || JSON.stringify(res);
      setMessages((m) => [...m, { role: "bot", text: answer }]);
    } catch (e) {
      setMessages((m) => [...m, { role: "bot", text: "⚠ Couldn't reach the coach API. Make sure /api/coach/ask is available on your backend." }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <div className="page-head">
        <h1 className="page-title">AI Coach</h1>
        <p className="page-sub">Powered by Gemini — personalized to your profile.</p>
      </div>

      <div className="chat">
        <div className="chat-body" ref={scrollRef}>
          {messages.map((m, i) => (<div key={i} className={"msg " + m.role}>{m.text}</div>))}
          {loading && <div className="msg bot"><span className="loader" /> Thinking…</div>}
        </div>
        <form className="chat-form" onSubmit={(e) => { e.preventDefault(); send(); }}>
          <input value={input} onChange={(e) => setInput(e.target.value)} placeholder="Ask your coach anything..." />
          <button className="btn btn-primary" type="submit" disabled={loading}>Send</button>
        </form>
      </div>

      <div className="chip-row">
        {suggestions.map((s) => (<span key={s} className="chip" onClick={() => send(s)}>{s}</span>))}
      </div>
    </div>
  );
}
