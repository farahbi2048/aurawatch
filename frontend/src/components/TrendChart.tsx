import type { Observation } from "../types";

interface Props {
  readings: Observation[];
}

export function TrendChart({ readings }: Props) {
  const values = readings.map((reading) => reading.pm25).filter((value): value is number => value !== null);
  if (values.length < 2) return <div className="chart-empty">Collecting trend data…</div>;

  const width = 600;
  const height = 176;
  const max = Math.max(25, ...values) * 1.12;
  const coordinates = values.map((value, index) => ({
    x: (index / (values.length - 1)) * width,
    y: height - (value / max) * height,
  }));
  const line = coordinates.map(({ x, y }, index) => `${index ? "L" : "M"}${x},${y}`).join(" ");
  const area = `${line} L${width},${height} L0,${height} Z`;
  const thresholdY = height - (25 / max) * height;

  return (
    <div className="chart-wrap">
      <svg viewBox={`0 0 ${width} ${height}`} className="trend-chart" preserveAspectRatio="none">
        <defs>
          <linearGradient id="areaGradient" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#4ee0bd" stopOpacity="0.42" />
            <stop offset="1" stopColor="#4ee0bd" stopOpacity="0" />
          </linearGradient>
        </defs>
        <line x1="0" x2={width} y1={thresholdY} y2={thresholdY} className="threshold-line" />
        <path d={area} fill="url(#areaGradient)" />
        <path d={line} className="trend-line" />
      </svg>
      <div className="chart-label chart-label-left">24 hours ago</div>
      <div className="chart-label chart-label-right">Now</div>
      <div className="threshold-label" style={{ top: `${(thresholdY / height) * 100}%` }}>Poor threshold · 25</div>
    </div>
  );
}

