import type { Observation, StationSummary } from "../types";

type StationSeed = [string, string, number, number, number];

const seeds: StationSeed[] = [
  ["ST", "Smithton", -40.851, 145.133, 4],
  ["WY", "Wynyard", -40.992, 145.719, 5],
  ["ER", "Emu River", -41.108, 145.883, 4],
  ["WU", "West Ulverstone", -41.159, 146.146, 6],
  ["SF", "Sheffield", -41.394, 146.338, 5],
  ["QT", "Queenstown", -42.081, 145.553, 3],
  ["DT", "Devonport", -41.185, 146.346, 7],
  ["LT", "Latrobe", -41.238, 146.42, 7],
  ["DL", "Deloraine", -41.522, 146.66, 8],
  ["HA", "Hadspen", -41.503, 147.067, 10],
  ["PE", "Perth", -41.572, 147.174, 9],
  ["LF", "Longford", -41.602, 147.119, 16],
  ["GB", "George Town", -41.111, 146.836, 4],
  ["EX", "Exeter", -41.306, 146.951, 5],
  ["SL", "South Launceston", -41.444, 147.148, 8],
  ["TI", "Ti Tree Bend (Launceston)", -41.417, 147.125, 9],
  ["LD", "Lilydale", -41.252, 147.217, 4],
  ["SC", "Scottsdale", -41.157, 147.514, 4],
  ["SH", "St Helens", -41.306, 148.219, 3],
  ["FI", "Fingal", -41.643, 147.981, 5],
  ["CT", "Campbell Town", -41.928, 147.491, 8],
  ["OL", "Oatlands", -42.3, 147.372, 6],
  ["BC", "Bream Creek", -42.819, 147.817, 5],
  ["TR", "Triabunna", -42.509, 147.913, 10],
  ["GR", "Gretna", -42.683, 146.936, 5],
  ["NN", "New Norfolk", -42.776, 147.054, 58],
  ["GO", "Glenorchy", -42.842, 147.271, 7],
  ["HT", "Hobart", -42.855, 147.315, 8],
  ["MT", "Old Beach", -42.757, 147.307, 4],
  ["JB", "Judbury", -43.009, 146.944, 3],
  ["HV", "Huonville", -43.032, 147.051, 12],
  ["GV", "Geeveston", -43.169, 146.927, 9],
  ["CY", "Cygnet", -43.159, 147.072, 8],
];

function category(value: number): string {
  if (value < 12.5) return "Good";
  if (value < 25) return "Fair";
  if (value < 50) return "Poor";
  if (value < 150) return "Very Poor";
  return "Extremely Poor";
}

export const demoStations: StationSummary[] = seeds.map(
  ([code, name, latitude, longitude, pm25]) => {
    const observation: Observation = {
      observed_at: new Date().toISOString(),
      pm25,
      pm10: pm25 + 5,
      temperature_c: 11.4,
      relative_humidity: 72,
      wind_speed_ms: 1.8,
      wind_direction_deg: 248,
      is_demo: 1,
      source: "AuraWatch bundled demonstration snapshot",
    };
    return {
      code,
      name,
      latitude,
      longitude,
      altitude_m: null,
      active: 1,
      rolling_hour_pm25: pm25,
      health_category: category(pm25),
      anomaly_score: code === "NN" ? 7.4 : Math.max(0.2, pm25 / 10),
      is_anomalous: code === "NN",
      alert_active: code === "NN",
      trend: code === "NN" ? "rising" : "steady",
      latest_observation: observation,
      data_mode: "demo",
    };
  },
);

export function demoReadings(station: StationSummary): Observation[] {
  const latest = station.latest_observation?.pm25 ?? 4;
  const now = Date.now();
  return Array.from({ length: 48 }, (_, index) => {
    const baseline = 4 + (station.code.charCodeAt(0) % 5);
    const wave = Math.sin(index / 5) * 1.7;
    const ramp = station.alert_active && index > 43 ? (index - 43) * 10 : 0;
    const value = index === 47 ? latest : Math.max(0, baseline + wave + ramp);
    return {
      observed_at: new Date(now - (47 - index) * 30 * 60 * 1000).toISOString(),
      pm25: Number(value.toFixed(1)),
      pm10: Number((value + 4).toFixed(1)),
      is_demo: 1,
      source: "AuraWatch simulated demonstration data",
    };
  });
}

