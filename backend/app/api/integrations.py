"""External Weather, SoilGrids, and Sentinel-2 NDVI integration endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from backend.app.authentication.security import get_current_user
from backend.app.models.db_models import User
from backend.app.schemas.pydantic_schemas import ExternalWeatherQuery
from backend.app.services.cache_tasks import cache_get, cache_set
from backend.app.services.external_data import (
    fetch_sentinel_ndvi,
    fetch_soilgrids_profile,
    fetch_weather_observation,
    get_integration_status,
)

router = APIRouter(prefix="/api/v1/integrations", tags=["External Data Integrations"])


@router.get("/status")
def integration_status(current_user: User = Depends(get_current_user)) -> dict:
    return get_integration_status()


@router.post("/weather")
def query_weather(payload: ExternalWeatherQuery, current_user: User = Depends(get_current_user)) -> dict:
    cache_key = f"wx:{payload.provider}:{payload.latitude:.2f}:{payload.longitude:.2f}"
    cached = cache_get(cache_key)
    if cached is not None:
        return {**cached, "cached": True}
    res = fetch_weather_observation(payload.latitude, payload.longitude, payload.provider)
    if res.get("status") == "ok":
        cache_set(cache_key, res, ttl_seconds=600)
    return {**res, "cached": False}


@router.get("/soil")
def query_soil(latitude: float, longitude: float, current_user: User = Depends(get_current_user)) -> dict:
    cache_key = f"soil:{latitude:.2f}:{longitude:.2f}"
    cached = cache_get(cache_key)
    if cached is not None:
        return {**cached, "cached": True}
    res = fetch_soilgrids_profile(latitude, longitude)
    if res.get("status") == "ok":
        cache_set(cache_key, res, ttl_seconds=1800)
    return {**res, "cached": False}


@router.get("/ndvi")
def query_ndvi(latitude: float, longitude: float, current_user: User = Depends(get_current_user)) -> dict:
    return fetch_sentinel_ndvi(latitude, longitude)
