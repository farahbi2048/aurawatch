import type { StationSummary } from "../types";

interface Props {
  stations: StationSummary[];
  selectedCode: string;
  onSelect: (station: StationSummary) => void;
}

const bounds = { minLat: -43.45, maxLat: -40.55, minLon: 144.65, maxLon: 148.55 };

function point(station: StationSummary) {
  const x = ((station.longitude - bounds.minLon) / (bounds.maxLon - bounds.minLon)) * 100;
  const y = ((bounds.maxLat - station.latitude) / (bounds.maxLat - bounds.minLat)) * 100;
  return { x, y };
}

function markerClass(station: StationSummary) {
  if (station.alert_active) return "marker-alert";
  if (station.health_category === "Poor" || station.health_category === "Very Poor") {
    return "marker-elevated";
  }
  if (station.health_category === "Fair") return "marker-fair";
  return "marker-good";
}

export function StationMap({ stations, selectedCode, onSelect }: Props) {
  return (
    <div className="map-shell" aria-label="Tasmania BLANkET station network map">
      <svg className="tas-map" viewBox="0 0 100 100" role="img">
        <defs>
          <linearGradient id="island" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stopColor="#174d48" />
            <stop offset="1" stopColor="#0a3434" />
          </linearGradient>
          <filter id="glow">
            <feGaussianBlur stdDeviation="1.6" result="blur" />
            <feMerge><feMergeNode in="blur" /><feMergeNode in="SourceGraphic" /></feMerge>
          </filter>
        </defs>
        <path
          className="island-shape"
          d="M47 4 61 7 69 15 77 20 80 31 75 39 79 50 73 60 70 73 61 83 54 96 43 91 35 84 27 81 23 70 17 62 21 52 16 43 23 35 24 24 33 17 38 9Z"
          fill="url(#island)"
        />
        <path className="island-line" d="M32 22 50 34 67 25M24 51 47 48 74 55M34 81 51 63 69 75" />
        {stations.map((station) => {
          const { x, y } = point(station);
          const selected = station.code === selectedCode;
          return (
            <g
              key={station.code}
              className={`map-marker ${markerClass(station)} ${selected ? "marker-selected" : ""}`}
              transform={`translate(${x} ${y})`}
              onClick={() => onSelect(station)}
              role="button"
              tabIndex={0}
              aria-label={`${station.name}, ${station.health_category}`}
              onKeyDown={(event) => event.key === "Enter" && onSelect(station)}
            >
              {station.alert_active && <circle r="3.1" className="marker-pulse" filter="url(#glow)" />}
              <circle r={selected ? 2.15 : 1.45} className="marker-core" />
            </g>
          );
        })}
      </svg>
      <div className="map-caption">
        <span>BLANkET network</span>
        <span>{stations.length} stations online</span>
      </div>
    </div>
  );
}

