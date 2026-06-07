import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { cacheGet, cacheSet, generateDiet, loadProfile } from "../services/api.js";

export default function Diet() {
  const [data, setData] = useState(cacheGet("fitvision_diet"));
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState("");

  const regen = async () => {
    const p = loadProfile();
    if (!p) { setErr("Please complete your profile first."); return; }
    setErr(""); setLoading(true);
    try {
      const d = await generateDiet(p);
      cacheSet("fitvision_diet", d);
      setData(d);
    } catch (e) { setErr(e?.response?.data?.detail || e.message); }
    finally { setLoading(false); }
  };

  useEffect(() => { if (!data && loadProfile()) regen(); /* eslint-disable-next-line */ }, []);

  if (!data) {
    return (
      <div className="empty-state">
        <h3>No diet plan yet</h3>
        <p>Set up your profile to generate a personalized AI diet.</p>
        <Link to="/profile" className="btn btn-primary" style={{ marginTop: 16 }}>Go to Profile</Link>
      </div>
    );
  }

  const meals =
  data.meal_plan ||
  data.diet_plan ||
  data.sample_daily_meal_plan ||
  data.meals ||
  [];
  const order = ["Breakfast", "Lunch", "Snacks", "Dinner"];
  const sorted = [...meals].sort((a, b) => order.indexOf(a.meal || a.name) - order.indexOf(b.meal || b.name));

  return (
    <div>
      <div className="page-head" style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", flexWrap: "wrap", gap: 12 }}>
        <div>
          <h1 className="page-title">Your AI Diet Plan</h1>
          <p className="page-sub">Macros and meals tuned to your target calories.</p>
        </div>
        <button className="btn btn-ghost" onClick={regen} disabled={loading}>
          {loading ? <><span className="loader" /> Regenerating</> : "↻ Regenerate"}
        </button>
      </div>

      {err && <div className="alert">{err}</div>}

      <div className="stats">
        <div className="stat"><div className="label">Target Calories</div><div className="value">
          {data.target_calories || data.daily_totals_approx?.calories || "—"}
        </div></div>
        <div className="stat"><div className="label">Protein (g)</div><div className="value">
          {
            data.protein ||
            data.protein_g ||
            data.macronutrient_breakdown?.protein_g ||
            "—"
          }
        </div></div>
        <div className="stat"><div className="label">Carbs (g)</div><div className="value">
          {
            data.carbs ||
            data.carbs_g ||
            data.macronutrient_breakdown?.carbohydrates_g ||
            "—"
          }
        </div></div>
        <div className="stat"><div className="label">Fats (g)</div><div className="value">
          {
            data.fats ||
            data.fats_g ||
            data.macronutrient_breakdown?.fats_g ||
            "—"
          }
        </div></div>
      </div>
      {data.diet_analysis && (
        <div className="card" style={{ marginBottom: 24 }}>
          <h3>Diet Analysis</h3>
          <p>{data.diet_analysis}</p>
        </div>
      )}

      {data.nutrition_strategy && (
        <div className="card" style={{ marginBottom: 24 }}>
          <h3>Nutrition Strategy</h3>
          <p>{data.nutrition_strategy}</p>
        </div>
      )}

      {data.nutrition_tips?.length > 0 && (
        <div className="card" style={{ marginBottom: 24 }}>
          <h3>Nutrition Tips</h3>
          <ul>
            {data.nutrition_tips.map((tip, i) => (
              <li key={i}>{tip}</li>
            ))}
          </ul>
        </div>
      )}

      {data.hydration_plan?.length > 0 && (
        <div className="card" style={{ marginBottom: 24 }}>
          <h3>Hydration Plan</h3>
          <ul>
            {data.hydration_plan.map((item, i) => (
              <li key={i}>{item}</li>
            ))}
          </ul>
        </div>
      )}
      <div className="meals">
        {sorted.map((m, i) => (
          <div className="meal" key={i}>
            <h4>{m.meal || m.name}</h4>

            {m.time && (
              <p>
                <strong>Time:</strong> {m.time}
              </p>
            )}

            {m.description && (
              <p style={{ marginBottom: 12 }}>
                {m.description}
              </p>
            )}

            {m.calories && (
              <div className="kcal">
                {m.calories} kcal
              </div>
            )}

            <ul>
              {(m.items || m.foods || []).map((it, j) => (
                <li key={j}>
                  {typeof it === "string"
                    ? it
                    : it.food || it.name}
                </li>
              ))}
            </ul>
          </div>
        ))}
      </div>
    </div>
  );
}
