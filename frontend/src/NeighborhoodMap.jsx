import { geoIdentity, geoPath } from "d3-geo";
import { useMemo, useState } from "react";

const WIDTH = 440;
const HEIGHT = 440;

// At city scale, shrinking longitude by cos(latitude) is an accurate flat
// projection, and it avoids d3's rules about polygon winding order.
function flatten(boundaries) {
  const [, latitude] = boundaries.features[0].geometry.coordinates[0][0][0];
  const squeeze = Math.cos((latitude * Math.PI) / 180);
  return {
    ...boundaries,
    features: boundaries.features.map((feature) => ({
      ...feature,
      geometry: {
        type: "MultiPolygon",
        coordinates: feature.geometry.coordinates.map((polygon) =>
          polygon.map((ring) => ring.map(([lon, lat]) => [lon * squeeze, lat])),
        ),
      },
    })),
  };
}

export default function NeighborhoodMap({ title, boundaries, fillFor, describe, labels = {}, selected, onSelect }) {
  const [hovered, setHovered] = useState(null);

  const shapes = useMemo(() => {
    const flat = flatten(boundaries);
    const projection = geoIdentity().reflectY(true).fitExtent([[8, 8], [WIDTH - 8, HEIGHT - 8]], flat);
    const path = geoPath(projection);
    return flat.features.map((feature) => ({
      name: feature.properties.name,
      d: path(feature),
      center: path.centroid(feature),
    }));
  }, [boundaries]);

  const outlined = shapes.filter(({ name }) => name === selected || name === hovered || labels[name]);

  return (
    <figure className="map">
      <figcaption>
        <h2>{title}</h2>
        <p aria-live="polite">{describe(hovered)}</p>
      </figcaption>
      <svg viewBox={`0 0 ${WIDTH} ${HEIGHT}`} role="img" aria-label={title} onMouseLeave={() => setHovered(null)}>
        {shapes.map(({ name, d }) => (
          <path
            key={name}
            d={d}
            fill={fillFor(name)}
            className={onSelect ? "area clickable" : "area"}
            onMouseEnter={() => setHovered(name)}
            onClick={onSelect && (() => onSelect(name))}
          />
        ))}
        {outlined.map(({ name, d }) => (
          <path key={name} d={d} className="outline" />
        ))}
        {shapes
          .filter(({ name }) => labels[name])
          .map(({ name, center: [x, y] }) => (
            <g key={name} className="badge" transform={`translate(${x},${y})`}>
              <circle r="11" />
              <text dy="0.35em">{labels[name]}</text>
            </g>
          ))}
      </svg>
    </figure>
  );
}
