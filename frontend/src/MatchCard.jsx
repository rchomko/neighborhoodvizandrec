const percent = (share) => `${(share * 100).toFixed(1)}%`;

function Bar({ share, max, className, label }) {
  return (
    <div className="bar-row" title={`${label}: ${percent(share)} of places`}>
      <span className={`bar ${className}`} style={{ width: `${(share / max) * 78}%` }} />
      <span className="bar-value">{percent(share)}</span>
    </div>
  );
}

export default function MatchCard({ rank, match, source, scaleMax }) {
  return (
    <article className="card">
      <header>
        <span className="rank">{rank}</span>
        <h3>{match.neighborhood}</h3>
        <span className="score">{Math.round(match.similarity * 100)}% similar</span>
      </header>
      {match.low_data && (
        <p className="warning">⚠ Based on only {match.place_count} places, so treat this match with care.</p>
      )}
      <dl>
        {match.shared.map((row) => (
          <div key={row.category}>
            <dt>{row.category}</dt>
            <dd>
              <Bar share={row.source_share} max={scaleMax} className="source" label={source} />
              <Bar share={row.target_share} max={scaleMax} className="target" label={match.neighborhood} />
            </dd>
          </div>
        ))}
      </dl>
    </article>
  );
}
