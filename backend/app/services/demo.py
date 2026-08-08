from __future__ import annotations

import json
import math
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

from app.database import Database


DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "stations.json"


def _rounded_now() -> datetime:
    now = datetime.now(timezone.utc)
    return now.replace(minute=(now.minute // 10) * 10, second=0, microsecond=0)


def seed_demo_database(database: Database, *, force: bool = False) -> int:
    if force:
        database.clear_demo_observations()
    elif database.observation_count() > 0:
        return 0

    stations = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    end = _rounded_now()
    observations: list[dict] = []

    for index, station in enumerate(stations):
        database.upsert_station(station)
        randomizer = random.Random(station["code"])
        base = 3.2 + (index % 7) * 0.65

        for step in range(144):
            observed_at = end - timedelta(minutes=(143 - step) * 10)
            hour_wave = 2.2 * max(0.0, math.sin((observed_at.hour - 5) / 24 * math.tau))
            pm25 = max(0.0, base + hour_wave + randomizer.uniform(-1.1, 1.1))
            if station["code"] == "NN" and step >= 141:
                pm25 = [31.0, 43.0, 58.0][step - 141]

            observations.append({
                "station_code": station["code"],
                "observed_at": observed_at.isoformat(),
                "pm25": round(pm25, 1),
                "pm10": round(pm25 + randomizer.uniform(2.0, 7.0), 1),
                "temperature_c": round(11 + randomizer.uniform(-3, 3), 1),
                "relative_humidity": round(68 + randomizer.uniform(-12, 12), 1),
                "wind_speed_ms": round(max(0, randomizer.uniform(0, 5)), 1),
                "wind_direction_deg": round(randomizer.uniform(0, 360), 0),
                "is_demo": 1,
                "source": "AuraWatch simulated demonstration data",
            })

    return database.insert_observations(observations)


def inject_demo_anomaly(database: Database, station_code: str) -> int:
    station = database.get_station(station_code)
    if station is None:
        raise KeyError(station_code)

    now = datetime.now(timezone.utc).replace(microsecond=0)
    inserted = 0
    for offset, pm25 in enumerate((34.0, 47.0, 67.0)):
        observation = {
            "station_code": station_code.upper(),
            "observed_at": (now + timedelta(seconds=offset)).isoformat(),
            "pm25": pm25,
            "pm10": pm25 + 6,
            "temperature_c": 9.8,
            "relative_humidity": 82.0,
            "wind_speed_ms": 0.7,
            "wind_direction_deg": 275.0,
            "is_demo": 1,
            "source": "AuraWatch simulated anomaly injection",
        }
        inserted += int(database.insert_observation(observation))
    return inserted
