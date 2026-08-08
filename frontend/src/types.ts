export type DataMode = "demo" | "live";
export type ConnectionState = "connecting" | "ready" | "offline";

export interface Observation {
  observed_at: string;
  pm25: number | null;
  pm10: number | null;
  temperature_c?: number | null;
  relative_humidity?: number | null;
  wind_speed_ms?: number | null;
  wind_direction_deg?: number | null;
  is_demo: number;
  source: string;
}

export interface StationSummary {
  code: string;
  name: string;
  latitude: number;
  longitude: number;
  altitude_m: number | null;
  active: number;
  rolling_hour_pm25: number | null;
  health_category: string;
  anomaly_score: number | null;
  is_anomalous: boolean;
  alert_active: boolean;
  trend: string;
  latest_observation: Observation | null;
  data_mode: DataMode;
  distance_km?: number;
}

export interface ReadingResponse {
  readings: Observation[];
}

