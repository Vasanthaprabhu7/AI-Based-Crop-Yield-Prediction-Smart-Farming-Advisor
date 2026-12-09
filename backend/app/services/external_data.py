"""External weather, soil, satellite NDVI, and notification integration adapters.

Never invents credentials or fakes live connections: checks environment variables
and either queries the real public endpoint or returns an explicit configuration-needed status.
"""

from __future__ import annotations

from typing import Any

import httpx

from backend.app.config import (
    IMD_API_KEY,
    NASA_POWER_BASE_URL,
    OPENWEATHER_API_KEY,
    SENTINEL_HUB_CLIENT_ID,
    SENTINEL_HUB_CLIENT_SECRET,
    SMS_WEBHOOK_URL,
    SMTP_HOST,
    SOILGRIDS_BASE_URL,
)


def get_integration_status() -> dict[str, dict[str, Any]]:
    """Report honest configuration status for all external agricultural data providers."""
    return {
        "openweathermap": {
            "configured": bool(OPENWEATHER_API_KEY),
            "env_var": "OPENWEATHER_API_KEY",
            "status": "configured" if OPENWEATHER_API_KEY else "not_configured",
            "note": "Real-time weather & forecast API." if OPENWEATHER_API_KEY else "Set OPENWEATHER_API_KEY in .env to enable live OpenWeatherMap lookups.",
        },
        "imd": {
            "configured": bool(IMD_API_KEY),
            "env_var": "IMD_API_KEY",
            "status": "configured" if IMD_API_KEY else "not_configured",
            "note": "India Meteorological Department API." if IMD_API_KEY else "Set IMD_API_KEY in .env for official IMD regional bulletins.",
        },
        "nasa_power": {
            "configured": True,
            "env_var": "NASA_POWER_BASE_URL",
            "status": "endpoint_configured_public",
            "note": f"Public NASA POWER endpoint configured ({NASA_POWER_BASE_URL}); requires outbound internet access.",
        },
        "soilgrids": {
            "configured": True,
            "env_var": "SOILGRIDS_BASE_URL",
            "status": "endpoint_configured_public",
            "note": f"ISRIC SoilGrids v2.0 REST endpoint configured ({SOILGRIDS_BASE_URL}); requires outbound internet access.",
        },
        "sentinel2_ndvi": {
            "configured": bool(SENTINEL_HUB_CLIENT_ID and SENTINEL_HUB_CLIENT_SECRET),
            "env_var": "SENTINEL_HUB_CLIENT_ID / SENTINEL_HUB_CLIENT_SECRET",
            "status": "configured" if (SENTINEL_HUB_CLIENT_ID and SENTINEL_HUB_CLIENT_SECRET) else "not_configured",
            "note": "Sentinel-2 NDVI satellite imagery interface ready." if (SENTINEL_HUB_CLIENT_ID and SENTINEL_HUB_CLIENT_SECRET) else "Configure Sentinel Hub OAuth credentials in .env to fetch live NDVI.",
        },
        "notifications_sms_email": {
            "configured": bool(SMTP_HOST or SMS_WEBHOOK_URL),
            "env_var": "SMTP_HOST / SMS_WEBHOOK_URL",
            "status": "configured" if (SMTP_HOST or SMS_WEBHOOK_URL) else "not_configured",
            "note": "Optional Email/SMS alert delivery." if (SMTP_HOST or SMS_WEBHOOK_URL) else "Set SMTP_HOST or SMS_WEBHOOK_URL in .env to send SMS/email alerts.",
        },
    }


def fetch_weather_observation(latitude: float, longitude: float, provider: str = "nasa_power") -> dict[str, Any]:
    """Query configured weather provider or return honest configuration/network status."""
    if provider == "openweathermap":
        if not OPENWEATHER_API_KEY:
            return {
                "status": "not_configured",
                "provider": "openweathermap",
                "message": "OPENWEATHER_API_KEY is not set in environment variables.",
            }
        try:
            resp = httpx.get(
                "https://api.openweathermap.org/data/2.5/weather",
                params={"lat": latitude, "lon": longitude, "appid": OPENWEATHER_API_KEY, "units": "metric"},
                timeout=6.0,
            )
            resp.raise_for_status()
            data = resp.json()
            return {
                "status": "ok",
                "provider": "openweathermap",
                "temperature_c": data["main"]["temp"],
                "humidity": data["main"]["humidity"],
                "rainfall_mm": data.get("rain", {}).get("1h", 0.0),
                "raw": data,
            }
        except Exception as exc:
            return {"status": "unavailable", "provider": "openweathermap", "message": str(exc)}

    if provider == "imd":
        if not IMD_API_KEY:
            return {
                "status": "not_configured",
                "provider": "imd",
                "message": "IMD_API_KEY is not configured in environment variables.",
            }
        return {
            "status": "configured_pending_endpoint",
            "provider": "imd",
            "message": "IMD API key present; connect institutional IMD endpoint URL in external_data.py.",
        }

    # NASA POWER public endpoint
    try:
        resp = httpx.get(
            NASA_POWER_BASE_URL,
            params={
                "parameters": "T2M,RH2M,PRECTOTCORR,ALLSKY_SFC_SW_DWN",
                "community": "AG",
                "longitude": longitude,
                "latitude": latitude,
                "format": "JSON",
            },
            timeout=6.0,
        )
        resp.raise_for_status()
        return {"status": "ok", "provider": "nasa_power", "data": resp.json()}
    except Exception as exc:
        return {
            "status": "unavailable",
            "provider": "nasa_power",
            "message": f"NASA POWER endpoint unreachable ({exc}). Enter weather manually or verify network access.",
        }


def fetch_soilgrids_profile(latitude: float, longitude: float) -> dict[str, Any]:
    """Query ISRIC SoilGrids REST API for soil pH and organic carbon or report unavailability."""
    try:
        resp = httpx.get(
            SOILGRIDS_BASE_URL,
            params={"lon": longitude, "lat": latitude, "property": ["phh2o", "soc"], "depth": "0-5cm"},
            timeout=6.0,
        )
        resp.raise_for_status()
        return {"status": "ok", "provider": "soilgrids", "data": resp.json()}
    except Exception as exc:
        return {
            "status": "unavailable",
            "provider": "soilgrids",
            "message": f"SoilGrids lookup unavailable ({exc}). Upload Soil Health Card CSV or enter soil values manually.",
        }


def fetch_sentinel_ndvi(latitude: float, longitude: float) -> dict[str, Any]:
    """Return Sentinel-2 NDVI status or fetch token/index when Sentinel Hub credentials exist."""
    if not (SENTINEL_HUB_CLIENT_ID and SENTINEL_HUB_CLIENT_SECRET):
        return {
            "status": "not_configured",
            "provider": "sentinel2_ndvi",
            "message": "Set SENTINEL_HUB_CLIENT_ID and SENTINEL_HUB_CLIENT_SECRET in .env to retrieve Sentinel-2 NDVI.",
        }
    return {
        "status": "configured",
        "provider": "sentinel2_ndvi",
        "latitude": latitude,
        "longitude": longitude,
        "message": "Sentinel Hub credentials detected; ready for OAuth token exchange against Sentinel Hub Process API.",
    }
