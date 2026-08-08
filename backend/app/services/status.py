from __future__ import annotations

import math
import statistics
from typing import Any


def health_category(rolling_hour_pm25: float | None) -> str:
    if rolling_hour_pm25 is None:
        return "Insufficient data"
    if rolling_hour_pm25 < 12.5:
        return "Good"
    if rolling_hour_pm25 < 25:
        return "Fair"
    if rolling_hour_pm25 < 50:
        return "Poor"
    if rolling_hour_pm25 < 150:
        return "Very Poor"
    return "Extremely Poor"


def summarize_readings(readings: list[dict[str, Any]]) -> dict[str, Any]:
    usable = [row for row in readings if row.get("pm25") is not None]
    if not usable:
        return {
            "latest": None,
            "rolling_hour_pm25": None,
            "health_category": "No data",
            "anomaly_score": None,
            "is_anomalous": False,
            "alert_active": False,
            "trend": "unknown",
        }

    latest = usable[-1]
    recent = usable[-6:]
    rolling_hour = (
        round(statistics.fmean(float(row["pm25"]) for row in recent), 1)
        if len(recent) == 6
        else None
    )

    baseline = [float(row["pm25"]) for row in usable[:-3]]
    anomaly_score: float | None = None
    if len(baseline) >= 12:
        median = statistics.median(baseline)
        deviations = [abs(value - median) for value in baseline]
        mad = statistics.median(deviations)
        scale = max(mad * 1.4826, 1.0)
        anomaly_score = round(max(0.0, (float(latest["pm25"]) - median) / scale), 2)

    last_three = [float(row["pm25"]) for row in usable[-3:]]
    persistent_elevation = len(last_three) == 3 and all(value >= 25 for value in last_three)
    is_anomalous = bool(
        anomaly_score is not None and anomaly_score >= 3.0 and float(latest["pm25"]) >= 12.5
    )

    if len(recent) < 2:
        trend = "unknown"
    else:
        delta = float(recent[-1]["pm25"]) - float(recent[0]["pm25"])
        trend = "rising" if delta >= 5 else "falling" if delta <= -5 else "steady"

    return {
        "latest": latest,
        "rolling_hour_pm25": rolling_hour,
        "health_category": health_category(rolling_hour),
        "anomaly_score": anomaly_score,
        "is_anomalous": is_anomalous,
        "alert_active": persistent_elevation or is_anomalous,
        "trend": trend,
    }


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    radius_km = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)
    value = (
        math.sin(delta_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2) ** 2
    )
    return radius_km * 2 * math.atan2(math.sqrt(value), math.sqrt(1 - value))
