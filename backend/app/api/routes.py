from __future__ import annotations

from datetime import datetime, timezone

import httpx
from fastapi import APIRouter, HTTPException, Query, Request

from app.services.demo import inject_demo_anomaly, seed_demo_database
from app.services.epa import ingest_live_data
from app.services.status import haversine_km, summarize_readings


router = APIRouter(prefix="/api/v1")


def _station_summary(request: Request, station: dict) -> dict:
    readings = request.app.state.database.readings(station["code"], limit=144)
    summary = summarize_readings(readings)
    latest = summary.pop("latest")
    return {
        **station,
        **summary,
        "latest_observation": latest,
        "data_mode": "live" if latest and not latest["is_demo"] else "demo",
    }


@router.get("/meta")
def meta(request: Request) -> dict:
    return {
        "name": "AuraWatch",
        "mode": "public-demo" if request.app.state.settings.public_demo_mode else "live",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "disclaimer": "Indicative monitoring support only; not an emergency or regulatory determination.",
    }


@router.get("/stations")
def stations(request: Request) -> list[dict]:
    return [_station_summary(request, station) for station in request.app.state.database.list_stations()]


@router.get("/stations/nearest")
def nearest_station(
    request: Request,
    latitude: float = Query(ge=-90, le=90),
    longitude: float = Query(ge=-180, le=180),
) -> dict:
    candidates = request.app.state.database.list_stations()
    if not candidates:
        raise HTTPException(status_code=404, detail="No stations are available")
    station = min(
        candidates,
        key=lambda item: haversine_km(latitude, longitude, item["latitude"], item["longitude"]),
    )
    result = _station_summary(request, station)
    result["distance_km"] = round(
        haversine_km(latitude, longitude, station["latitude"], station["longitude"]), 1
    )
    return result


@router.get("/stations/{station_code}/readings")
def station_readings(
    request: Request,
    station_code: str,
    limit: int = Query(default=144, ge=1, le=1008),
) -> dict:
    station = request.app.state.database.get_station(station_code)
    if station is None:
        raise HTTPException(status_code=404, detail="Station not found")
    readings = request.app.state.database.readings(station_code, limit=limit)
    return {"station": station, "readings": readings, "summary": summarize_readings(readings)}


@router.post("/ingest/live")
async def ingest(request: Request) -> dict:
    try:
        result = await ingest_live_data(request.app.state.database)
    except (httpx.HTTPError, ValueError) as exc:
        raise HTTPException(status_code=502, detail=f"EPA ingestion failed: {exc}") from exc
    return {**result, "data_mode": "live"}


@router.post("/demo/reset")
def reset_demo(request: Request) -> dict:
    if not request.app.state.settings.public_demo_mode:
        raise HTTPException(status_code=403, detail="Demo controls are disabled")
    inserted = seed_demo_database(request.app.state.database, force=True)
    return {"observations_inserted": inserted, "data_mode": "demo"}


@router.post("/demo/anomaly/{station_code}")
def demo_anomaly(request: Request, station_code: str) -> dict:
    if not request.app.state.settings.public_demo_mode:
        raise HTTPException(status_code=403, detail="Demo controls are disabled")
    try:
        inserted = inject_demo_anomaly(request.app.state.database, station_code)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Station not found") from exc
    return {"observations_inserted": inserted, "station_code": station_code.upper()}

