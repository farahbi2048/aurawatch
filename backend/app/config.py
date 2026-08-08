from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


BACKEND_ROOT = Path(__file__).resolve().parents[1]


def _as_bool(value: str | None, default: bool) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    app_name: str = "AuraWatch API"
    environment: str = os.getenv("ENVIRONMENT", "development")
    database_url: str = os.getenv(
        "DATABASE_URL", f"sqlite:///{(BACKEND_ROOT / 'data' / 'aurawatch.db').as_posix()}"
    )
    public_demo_mode: bool = _as_bool(os.getenv("PUBLIC_DEMO_MODE"), True)
    allowed_origins: tuple[str, ...] = tuple(
        origin.strip()
        for origin in os.getenv(
            "ALLOWED_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173,http://127.0.0.1:4173",
        ).split(",")
        if origin.strip()
    )
    epa_particle_url: str = os.getenv(
        "EPA_PARTICLE_URL",
        "https://epa.tas.gov.au/air/live/epa_tas_latest_particle_data.txt",
    )
    epa_met_url: str = os.getenv(
        "EPA_MET_URL", "https://epa.tas.gov.au/air/live/epa_tas_latest_met.txt"
    )


settings = Settings()
