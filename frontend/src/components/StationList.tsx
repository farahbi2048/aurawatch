import type { StationSummary } from "../types";

interface Props {
  stations: StationSummary[];
  selectedCode: string;
  onSelect: (station: StationSummary) => void;
}

export function StationList({ stations, selectedCode, onSelect }: Props) {
  const sorted = [...stations].sort((a, b) => {
    if (a.alert_active !== b.alert_active) return a.alert_active ? -1 : 1;
    return (b.rolling_hour_pm25 ?? -1) - (a.rolling_hour_pm25 ?? -1);
  });
  return (
    <div className="station-list">
      {sorted.map((station) => (
        <button
          className={`station-row ${station.code === selectedCode ? "station-row-selected" : ""}`}
          key={station.code}
          onClick={() => onSelect(station)}
        >
          <span className={`quality-dot quality-${station.health_category.toLowerCase().replace(" ", "-")}`} />
          <span className="station-row-name">{station.name}</span>
          <span className="station-row-value">
            {station.rolling_hour_pm25?.toFixed(1) ?? "—"}
            <small> µg/m³</small>
          </span>
        </button>
      ))}
    </div>
  );
}

