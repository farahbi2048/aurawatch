import type { StationSummary } from "../types";

export function distanceKm(lat1: number, lon1: number, lat2: number, lon2: number): number {
  const toRadians = (value: number) => (value * Math.PI) / 180;
  const earthRadius = 6371;
  const deltaLat = toRadians(lat2 - lat1);
  const deltaLon = toRadians(lon2 - lon1);
  const value =
    Math.sin(deltaLat / 2) ** 2 +
    Math.cos(toRadians(lat1)) *
      Math.cos(toRadians(lat2)) *
      Math.sin(deltaLon / 2) ** 2;
  return earthRadius * 2 * Math.atan2(Math.sqrt(value), Math.sqrt(1 - value));
}

export function nearestStation(
  stations: StationSummary[],
  latitude: number,
  longitude: number,
): StationSummary {
  return stations.reduce((nearest, station) =>
    distanceKm(latitude, longitude, station.latitude, station.longitude) <
    distanceKm(latitude, longitude, nearest.latitude, nearest.longitude)
      ? station
      : nearest,
  );
}

