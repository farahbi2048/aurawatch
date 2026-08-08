import type { ReadingResponse, StationSummary } from "../types";

const API_URL = (import.meta.env.VITE_API_URL || "http://localhost:8000").replace(/\/$/, "");

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...init?.headers },
  });
  if (!response.ok) {
    const message = await response.text();
    throw new Error(message || `API request failed with ${response.status}`);
  }
  return response.json() as Promise<T>;
}

export const api = {
  health: () => request<{ status: string }>("/health"),
  stations: () => request<StationSummary[]>("/api/v1/stations"),
  readings: (code: string) =>
    request<ReadingResponse>(`/api/v1/stations/${encodeURIComponent(code)}/readings`),
  ingestLive: () => request("/api/v1/ingest/live", { method: "POST" }),
  injectAnomaly: (code: string) =>
    request(`/api/v1/demo/anomaly/${encodeURIComponent(code)}`, { method: "POST" }),
};

