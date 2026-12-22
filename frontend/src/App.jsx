import { useEffect, useState } from "react";
import { getBoundaries, getOptions, getRecommendations } from "./api.js";
import MatchCard from "./MatchCard.jsx";
import NeighborhoodMap from "./NeighborhoodMap.jsx";

const STEPS = 6;

/** Map a score to one of six shades, from the lowest score shown to the highest. */
export function shade(score, scores) {
  const values = Object.values(scores);
  const low = Math.min(...values);
  const span = Math.max(...values) - low || 1;
  const step = Math.min(STEPS, 1 + Math.floor(((score - low) / span) * STEPS));
  return `var(--ramp-${step})`;
}

export default function App() {
  const [setup, setSetup] = useState(null);
  const [neighborhood, setNeighborhood] = useState("Wicker Park");
  const [activities, setActivities] = useState([]);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    Promise.all([getOptions(), getBoundaries("chicago"), getBoundaries("washingtondc")])
      .then(([options, chicago, dc]) => setSetup({ ...options, chicago, dc }))
      .catch((e) => setError(e.message));
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    getRecommendations(neighborhood, activities, controller.signal)
      .then((data) => {
        setResult({ ...data, neighborhood });
        setError(null);
      })
      .catch((e) => {
        if (e.name !== "AbortError") setError(e.message);
      });
    return () => controller.abort();
  }, [neighborhood, activities]);

  const addActivity = (event) => setActivities([...activities, event.target.value]);
  const removeActivity = (name) => setActivities(activities.filter((a) => a !== name));

  if (error) return <main><p role="alert" className="warning">⚠ {error}</p></main>;
  if (!setup || !result) return <main><p>Loading…</p></main>;

  const { matches, scores } = result;
  const ranks = Object.fromEntries(matches.map((m, i) => [m.neighborhood, i + 1]));
  const scaleMax = Math.max(
    0.01,
    ...matches.flatMap((m) => m.shared.flatMap((s) => [s.source_share, s.target_share])),
  );

  return (
    <main>
      <header className="intro">
        <h1>Neighborhood Matcher</h1>
        <p>Pick a Chicago neighborhood you like, and find the parts of Washington, D.C. with the most similar mix of places.</p>
      </header>

      <section className="controls">
        <label>
          Chicago neighborhood
          <select value={neighborhood} onChange={(e) => setNeighborhood(e.target.value)}>
            {setup.neighborhoods.map((name) => <option key={name}>{name}</option>)}
          </select>
        </label>
        <label>
          What matters most to you (optional)
          <select value="" onChange={addActivity}>
            <option value="" disabled>Add a type of place…</option>
            {setup.activities.filter((a) => !activities.includes(a)).map((name) => <option key={name}>{name}</option>)}
          </select>
        </label>
        {activities.length > 0 && (
          <div className="chips">
            {activities.map((name) => (
              <button key={name} onClick={() => removeActivity(name)} aria-label={`Remove ${name}`}>{name} ×</button>
            ))}
          </div>
        )}
      </section>

      <section className="maps">
        <NeighborhoodMap
          title="Chicago"
          boundaries={setup.chicago}
          selected={neighborhood}
          onSelect={setNeighborhood}
          fillFor={(name) => (name === neighborhood ? "var(--source)" : "var(--land)")}
          describe={(name) => name ?? `${neighborhood} selected. Click another to compare.`}
        />
        <div>
          <NeighborhoodMap
            title="Washington, D.C."
            boundaries={setup.dc}
            labels={ranks}
            fillFor={(name) => shade(scores[name], scores)}
            describe={(name) => (name ? `${name}: ${Math.round(scores[name] * 100)}% similar` : "Darker means more similar. Hover for scores.")}
          />
        </div>
      </section>

      <section>
        <div className="results-head">
          <h2>Closest matches for {result.neighborhood}</h2>
          <p className="legend">
            Share of all places: <span className="key source" /> {result.neighborhood} <span className="key target" /> D.C. match
          </p>
        </div>
        <div className="cards">
          {matches.map((match, i) => (
            <MatchCard key={match.neighborhood} rank={i + 1} match={match} source={result.neighborhood} scaleMax={scaleMax} />
          ))}
        </div>
      </section>

      <details>
        <summary>All {Object.keys(scores).length} D.C. scores</summary>
        <table>
          <thead><tr><th>Neighborhood</th><th>Similarity</th></tr></thead>
          <tbody>
            {Object.entries(scores).sort((a, b) => b[1] - a[1]).map(([name, score]) => (
              <tr key={name}><td>{name}</td><td>{Math.round(score * 100)}%</td></tr>
            ))}
          </tbody>
        </table>
      </details>
    </main>
  );
}
