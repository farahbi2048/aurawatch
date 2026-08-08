from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator


SCHEMA = """
CREATE TABLE IF NOT EXISTS stations (
    code TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    latitude REAL NOT NULL,
    longitude REAL NOT NULL,
    altitude_m REAL,
    active INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS observations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    station_code TEXT NOT NULL REFERENCES stations(code),
    observed_at TEXT NOT NULL,
    pm25 REAL,
    pm10 REAL,
    temperature_c REAL,
    relative_humidity REAL,
    wind_speed_ms REAL,
    wind_direction_deg REAL,
    is_demo INTEGER NOT NULL DEFAULT 0,
    source TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(station_code, observed_at, is_demo)
);

CREATE INDEX IF NOT EXISTS idx_observations_station_time
ON observations(station_code, observed_at DESC);
"""


def _sqlite_path(database_url: str) -> Path:
    prefix = "sqlite:///"
    if not database_url.startswith(prefix):
        raise ValueError("AuraWatch MVP currently supports sqlite:/// database URLs")
    raw_path = database_url[len(prefix) :]
    return Path(raw_path).expanduser().resolve()


class Database:
    def __init__(self, database_url: str):
        self.path = _sqlite_path(database_url)

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(self.path, timeout=15, check_same_thread=False)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA journal_mode = WAL")
        try:
            yield connection
            connection.commit()
        finally:
            connection.close()

    def initialize(self) -> None:
        with self.connect() as connection:
            connection.executescript(SCHEMA)

    def observation_count(self) -> int:
        with self.connect() as connection:
            row = connection.execute("SELECT COUNT(*) AS count FROM observations").fetchone()
        return int(row["count"])

    def upsert_station(self, station: dict[str, Any]) -> None:
        with self.connect() as connection:
            connection.execute(
                """
                INSERT INTO stations(code, name, latitude, longitude, altitude_m, active)
                VALUES(:code, :name, :latitude, :longitude, :altitude_m, 1)
                ON CONFLICT(code) DO UPDATE SET
                    name=excluded.name,
                    latitude=excluded.latitude,
                    longitude=excluded.longitude,
                    altitude_m=excluded.altitude_m,
                    active=1
                """,
                station,
            )

    def insert_observation(self, observation: dict[str, Any]) -> bool:
        with self.connect() as connection:
            cursor = connection.execute(
                """
                INSERT OR IGNORE INTO observations(
                    station_code, observed_at, pm25, pm10, temperature_c,
                    relative_humidity, wind_speed_ms, wind_direction_deg,
                    is_demo, source
                ) VALUES(
                    :station_code, :observed_at, :pm25, :pm10, :temperature_c,
                    :relative_humidity, :wind_speed_ms, :wind_direction_deg,
                    :is_demo, :source
                )
                """,
                observation,
            )
        return cursor.rowcount > 0

    def insert_observations(self, observations: list[dict[str, Any]]) -> int:
        if not observations:
            return 0
        with self.connect() as connection:
            before = connection.total_changes
            connection.executemany(
                """
                INSERT OR IGNORE INTO observations(
                    station_code, observed_at, pm25, pm10, temperature_c,
                    relative_humidity, wind_speed_ms, wind_direction_deg,
                    is_demo, source
                ) VALUES(
                    :station_code, :observed_at, :pm25, :pm10, :temperature_c,
                    :relative_humidity, :wind_speed_ms, :wind_direction_deg,
                    :is_demo, :source
                )
                """,
                observations,
            )
            inserted = connection.total_changes - before
        return inserted

    def list_stations(self) -> list[dict[str, Any]]:
        with self.connect() as connection:
            rows = connection.execute(
                "SELECT * FROM stations WHERE active = 1 ORDER BY name"
            ).fetchall()
        return [dict(row) for row in rows]

    def get_station(self, code: str) -> dict[str, Any] | None:
        with self.connect() as connection:
            row = connection.execute(
                "SELECT * FROM stations WHERE code = ?", (code.upper(),)
            ).fetchone()
        return dict(row) if row else None

    def readings(
        self, station_code: str, *, limit: int = 144, prefer_live: bool = True
    ) -> list[dict[str, Any]]:
        with self.connect() as connection:
            live_count = connection.execute(
                "SELECT COUNT(*) AS count FROM observations WHERE station_code = ? AND is_demo = 0",
                (station_code.upper(),),
            ).fetchone()["count"]
            is_demo = 0 if prefer_live and live_count else 1
            rows = connection.execute(
                """
                SELECT * FROM observations
                WHERE station_code = ? AND is_demo = ?
                ORDER BY observed_at DESC LIMIT ?
                """,
                (station_code.upper(), is_demo, limit),
            ).fetchall()
        return [dict(row) for row in reversed(rows)]

    def clear_demo_observations(self) -> None:
        with self.connect() as connection:
            connection.execute("DELETE FROM observations WHERE is_demo = 1")
