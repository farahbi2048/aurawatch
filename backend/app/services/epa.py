from __future__ import annotations

import csv
import io
import math
import re
from datetime import datetime, timedelta, timezone
from typing import Any

import httpx

from app.config import settings
from app.database import Database


AEST = timezone(timedelta(hours=10))
DATE_PATTERN = re.compile(r"YYYYMMDD:\s*(\d{8})")


def _number(value: str, *, missing_below: float = -90) -> float | None:
    try:
        number = float(value.strip())
    except (TypeError, ValueError):
        return None
    return None if not math.isfinite(number) or number <= missing_below else number


def _file_date(text: str) -> datetime:
    match = DATE_PATTERN.search(text)
    if not match:
        raise ValueError("EPA data did not include its production date")
    return datetime.strptime(match.group(1), "%Y%m%d").replace(tzinfo=AEST)


def _rows(text: str) -> list[list[str]]:
    content = "\n".join(line for line in text.splitlines() if line.strip() and not line.startswith("#"))
    return [[cell.strip() for cell in row] for row in csv.reader(io.StringIO(content))]


def _observed_at(file_date: datetime, hhmmss: str) -> str | None:
    value = hhmmss.strip()
    if value == "999999" or len(value) != 6:
        return None
    parsed = file_date.replace(
        hour=int(value[0:2]), minute=int(value[2:4]), second=int(value[4:6])
    )
    return parsed.astimezone(timezone.utc).isoformat()


def parse_particle_data(text: str) -> list[dict[str, Any]]:
    file_date = _file_date(text)
    parsed: list[dict[str, Any]] = []
    for row in _rows(text):
        if len(row) < 8:
            continue
        observed_at = _observed_at(file_date, row[1])
        pm25, pm10 = _number(row[2]), _number(row[3])
        latitude, longitude = _number(row[4]), _number(row[5])
        if not observed_at or pm25 is None or latitude is None or longitude is None:
            continue
        parsed.append(
            {
                "code": row[0],
                "observed_at": observed_at,
                "pm25": pm25,
                "pm10": pm10,
                "latitude": latitude,
                "longitude": longitude,
                "altitude_m": _number(row[6]),
                "name": row[7],
            }
        )
    return parsed


def parse_met_data(text: str) -> dict[str, dict[str, float | None]]:
    parsed: dict[str, dict[str, float | None]] = {}
    for row in _rows(text):
        if len(row) < 16 or row[1] == "999999":
            continue
        parsed[row[0]] = {
            "temperature_c": _number(row[2]),
            "relative_humidity": _number(row[5]),
            "wind_speed_ms": _number(row[9]),
            "wind_direction_deg": _number(row[11]),
        }
    return parsed


async def ingest_live_data(database: Database) -> dict[str, Any]:
    async with httpx.AsyncClient(timeout=20, follow_redirects=True) as client:
        particle_response, met_response = await client.get(
            settings.epa_particle_url
        ), await client.get(settings.epa_met_url)
        particle_response.raise_for_status()
        met_response.raise_for_status()

    particles = parse_particle_data(particle_response.text)
    met = parse_met_data(met_response.text)
    inserted = 0

    for row in particles:
        database.upsert_station(row)
        weather = met.get(row["code"], {})
        inserted += int(
            database.insert_observation(
                {
                    "station_code": row["code"],
                    "observed_at": row["observed_at"],
                    "pm25": row["pm25"],
                    "pm10": row["pm10"],
                    "temperature_c": weather.get("temperature_c"),
                    "relative_humidity": weather.get("relative_humidity"),
                    "wind_speed_ms": weather.get("wind_speed_ms"),
                    "wind_direction_deg": weather.get("wind_direction_deg"),
                    "is_demo": 0,
                    "source": "EPA Tasmania BLANkET indicative data",
                }
            )
        )

    return {"stations_received": len(particles), "observations_inserted": inserted}
