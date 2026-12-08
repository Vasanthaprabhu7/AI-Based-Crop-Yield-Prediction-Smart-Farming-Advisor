"""Transparent crop recommendation and rule-based smart farming advisory engine."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

# Transparent agronomic reference ranges used for advisory checks and fallback scoring
AGRONOMIC_PROFILES: dict[str, dict[str, Any]] = {
    "Rice": {
        "ph": (5.5, 7.0),
        "rain": (1000.0, 2200.0),
        "temp": (20.0, 34.0),
        "hum": (65.0, 90.0),
        "n": (70.0, 140.0),
        "p": (30.0, 70.0),
        "k": (30.0, 70.0),
        "soils": ["Alluvial", "Clay", "Loamy"],
        "water_demand": "High",
        "sowing_months": ["June", "July", "November", "December"],
        "window_note": "Kharif (June-July) or Rabi/Samba (November-December) with assured water.",
    },
    "Wheat": {
        "ph": (6.0, 7.5),
        "rain": (350.0, 900.0),
        "temp": (12.0, 25.0),
        "hum": (45.0, 70.0),
        "n": (80.0, 145.0),
        "p": (35.0, 75.0),
        "k": (25.0, 60.0),
        "soils": ["Alluvial", "Loamy", "Clay"],
        "water_demand": "Moderate",
        "sowing_months": ["November", "December"],
        "window_note": "Rabi cool-season crop typically sown in November-December.",
    },
    "Maize": {
        "ph": (5.8, 7.2),
        "rain": (500.0, 1100.0),
        "temp": (18.0, 32.0),
        "hum": (50.0, 80.0),
        "n": (75.0, 140.0),
        "p": (35.0, 70.0),
        "k": (30.0, 65.0),
        "soils": ["Loamy", "Alluvial", "Red"],
        "water_demand": "Moderate",
        "sowing_months": ["June", "July", "January", "February"],
        "window_note": "Kharif (June-July) or irrigated spring/Rabi (January-February).",
    },
    "Sugarcane": {
        "ph": (6.0, 7.8),
        "rain": (1000.0, 2000.0),
        "temp": (22.0, 35.0),
        "hum": (60.0, 85.0),
        "n": (120.0, 220.0),
        "p": (50.0, 100.0),
        "k": (60.0, 130.0),
        "soils": ["Alluvial", "Black", "Loamy"],
        "water_demand": "High",
        "sowing_months": ["January", "February", "March", "October"],
        "window_note": "Spring planting (Jan-Mar) or autumn planting (Oct) with year-round irrigation.",
    },
    "Cotton": {
        "ph": (6.2, 8.2),
        "rain": (500.0, 1050.0),
        "temp": (21.0, 35.0),
        "hum": (45.0, 75.0),
        "n": (60.0, 125.0),
        "p": (30.0, 65.0),
        "k": (30.0, 70.0),
        "soils": ["Black", "Alluvial", "Red"],
        "water_demand": "Moderate",
        "sowing_months": ["May", "June", "July"],
        "window_note": "Warm Kharif window (May-July) with dry weather at boll-opening stage.",
    },
    "Groundnut": {
        "ph": (5.8, 7.0),
        "rain": (450.0, 900.0),
        "temp": (22.0, 33.0),
        "hum": (50.0, 75.0),
        "n": (20.0, 55.0),
        "p": (35.0, 75.0),
        "k": (30.0, 70.0),
        "soils": ["Sandy", "Red", "Loamy"],
        "water_demand": "Low-Moderate",
        "sowing_months": ["June", "July", "December", "January"],
        "window_note": "Rainfed Kharif (June-July) or irrigated Rabi/Summer (Dec-Jan).",
    },
    "Soybean": {
        "ph": (6.0, 7.0),
        "rain": (550.0, 1000.0),
        "temp": (20.0, 31.0),
        "hum": (55.0, 80.0),
        "n": (25.0, 60.0),
        "p": (40.0, 80.0),
        "k": (25.0, 60.0),
        "soils": ["Black", "Loamy"],
        "water_demand": "Moderate",
        "sowing_months": ["June", "July"],
        "window_note": "Onset of monsoon in Kharif (June-July) in well-drained soils.",
    },
    "Millet": {
        "ph": (5.5, 7.8),
        "rain": (250.0, 700.0),
        "temp": (24.0, 36.0),
        "hum": (35.0, 68.0),
        "n": (35.0, 80.0),
        "p": (20.0, 50.0),
        "k": (20.0, 55.0),
        "soils": ["Sandy", "Red", "Loamy"],
        "water_demand": "Low",
        "sowing_months": ["June", "July", "October"],
        "window_note": "Drought-resilient crop suited for June-July (Kharif) or October (Rabi).",
    },
}


def _range_fit_score(value: float, low: float, high: float, scale: float) -> float:
    """Return a smooth [0, 1] suitability score: 1 inside [low, high], decaying outside."""
    if low <= value <= high:
        return 1.0
    dist = (low - value) if value < low else (value - high)
    return float(np.exp(-((dist / max(scale, 1e-3)) ** 2)))


def recommend_crops(
    soil_type: str,
    soil_ph: float,
    nitrogen: float,
    phosphorus: float,
    potassium: float,
    rainfall_mm: float,
    temperature_c: float,
    humidity: float,
    df: pd.DataFrame | None = None,
    top_n: int = 3,
) -> list[dict[str, Any]]:
    """Rank crops transparently using dataset statistical patterns and agronomic profiles."""
    # Build dataset-driven profiles when dataset is supplied
    dataset_stats: dict[str, dict[str, Any]] = {}
    if df is not None and not df.empty:
        for crop_name, grp in df.groupby("Crop"):
            if len(grp) < 3:
                continue
            top_soils = grp["Soil_Type"].value_counts(normalize=True)
            preferred_soils = top_soils[top_soils >= 0.15].index.tolist() or [str(grp["Soil_Type"].mode().iloc[0])]
            dataset_stats[str(crop_name)] = {
                "ph": (float(grp["Soil_pH"].quantile(0.15)), float(grp["Soil_pH"].quantile(0.85))),
                "rain": (float(grp["Rainfall_mm"].quantile(0.15)), float(grp["Rainfall_mm"].quantile(0.85))),
                "temp": (float(grp["Temperature_C"].quantile(0.15)), float(grp["Temperature_C"].quantile(0.85))),
                "hum": (float(grp["Humidity"].quantile(0.15)), float(grp["Humidity"].quantile(0.85))),
                "n": (float(grp["Nitrogen"].quantile(0.15)), float(grp["Nitrogen"].quantile(0.85))),
                "p": (float(grp["Phosphorus"].quantile(0.15)), float(grp["Phosphorus"].quantile(0.85))),
                "k": (float(grp["Potassium"].quantile(0.15)), float(grp["Potassium"].quantile(0.85))),
                "soils": preferred_soils,
                "avg_yield": round(float(grp["Yield_Ton_Per_Hectare"].mean()), 2),
                "count": int(len(grp)),
            }

    candidate_crops = sorted(set(AGRONOMIC_PROFILES.keys()) | set(dataset_stats.keys()))
    scored: list[dict[str, Any]] = []

    for crop in candidate_crops:
        prof = dataset_stats.get(crop) or AGRONOMIC_PROFILES[crop]
        agro_ref = AGRONOMIC_PROFILES.get(crop, {})

        ph_score = _range_fit_score(soil_ph, *prof["ph"], scale=1.0)
        rain_score = _range_fit_score(rainfall_mm, *prof["rain"], scale=350.0)
        temp_score = _range_fit_score(temperature_c, *prof["temp"], scale=6.0)
        hum_score = _range_fit_score(humidity, *prof["hum"], scale=18.0)
        n_score = _range_fit_score(nitrogen, *prof["n"], scale=45.0)
        p_score = _range_fit_score(phosphorus, *prof["p"], scale=25.0)
        k_score = _range_fit_score(potassium, *prof["k"], scale=35.0)
        soil_match = 1.0 if soil_type in prof["soils"] else 0.45

        nutrient_score = (n_score + p_score + k_score) / 3.0
        weighted_score = (
            0.22 * rain_score
            + 0.20 * temp_score
            + 0.18 * soil_match
            + 0.15 * ph_score
            + 0.15 * nutrient_score
            + 0.10 * hum_score
        ) * 100.0

        # Build human-readable explanations
        strengths: list[str] = []
        cautions: list[str] = []
        if soil_type in prof["soils"]:
            strengths.append(f"{soil_type} soil matches typical {crop} cultivation")
        else:
            cautions.append(f"typically prefers {', '.join(prof['soils'])} soil rather than {soil_type}")

        if prof["ph"][0] <= soil_ph <= prof["ph"][1]:
            strengths.append(f"soil pH ({soil_ph:.1f}) is within the {prof['ph'][0]:.1f}-{prof['ph'][1]:.1f} range")
        else:
            cautions.append(f"soil pH ({soil_ph:.1f}) sits outside {prof['ph'][0]:.1f}-{prof['ph'][1]:.1f}")

        if rain_score >= 0.85:
            rain_label = f"Good match ({rainfall_mm:.0f} mm vs typical {prof['rain'][0]:.0f}-{prof['rain'][1]:.0f} mm)"
        elif rain_score >= 0.5:
            rain_label = f"Moderate match ({rainfall_mm:.0f} mm; typical {prof['rain'][0]:.0f}-{prof['rain'][1]:.0f} mm)"
        else:
            rain_label = f"Mismatch risk ({rainfall_mm:.0f} mm vs typical {prof['rain'][0]:.0f}-{prof['rain'][1]:.0f} mm)"

        if temp_score >= 0.85:
            temp_label = f"Optimal ({temperature_c:.1f} °C vs typical {prof['temp'][0]:.1f}-{prof['temp'][1]:.1f} °C)"
        elif temp_score >= 0.5:
            temp_label = f"Acceptable ({temperature_c:.1f} °C; typical {prof['temp'][0]:.1f}-{prof['temp'][1]:.1f} °C)"
        else:
            temp_label = f"Thermal stress risk ({temperature_c:.1f} °C vs typical {prof['temp'][0]:.1f}-{prof['temp'][1]:.1f} °C)"

        reason_parts = []
        if strengths:
            reason_parts.append("Favorable: " + "; ".join(strengths) + ".")
        if cautions:
            reason_parts.append("Watch-outs: " + "; ".join(cautions) + ".")
        if not reason_parts:
            reason_parts.append(f"Balanced match across moisture, temperature, and nutrient profile for {crop}.")

        scored.append(
            {
                "crop": crop,
                "suitability_score": round(weighted_score, 1),
                "reason": " ".join(reason_parts),
                "suitable_soil_conditions": f"Preferred soils: {', '.join(prof['soils'])} | Ideal pH: {prof['ph'][0]:.1f}-{prof['ph'][1]:.1f}",
                "rainfall_suitability": rain_label,
                "temperature_suitability": temp_label,
                "water_demand": agro_ref.get("water_demand", "Moderate"),
                "dataset_avg_yield": prof.get("avg_yield"),
                "source": "Dataset Pattern + Agronomic Profile" if crop in dataset_stats else "Agronomic Reference Profile",
            }
        )

    scored.sort(key=lambda item: item["suitability_score"], reverse=True)
    return scored[:top_n]


def analyze_fertilizer_and_soil(
    nitrogen: float,
    phosphorus: float,
    potassium: float,
    soil_ph: float,
    crop: str | None = None,
) -> dict[str, Any]:
    """Evaluate NPK levels and soil pH and return general nutrient management guidance."""
    prof = AGRONOMIC_PROFILES.get(crop or "", {})
    n_low, n_high = prof.get("n", (50.0, 120.0))
    p_low, p_high = prof.get("p", (25.0, 65.0))
    k_low, k_high = prof.get("k", (25.0, 65.0))

    def _classify(val: float, low: float, high: float) -> str:
        if val < low:
            return "Low"
        if val > high:
            return "High"
        return "Optimal"

    n_status = _classify(nitrogen, n_low, n_high)
    p_status = _classify(phosphorus, p_low, p_high)
    k_status = _classify(potassium, k_low, k_high)

    guidance: list[str] = []
    if n_status == "Low":
        guidance.append(
            f"Nitrogen ({nitrogen:.1f} kg/ha) is below the typical range ({n_low:.0f}-{n_high:.0f}). "
            "Consider split applications of nitrogen-rich fertilizer or green manure/compost."
        )
    elif n_status == "High":
        guidance.append(
            f"Nitrogen ({nitrogen:.1f} kg/ha) is relatively high; avoid excessive urea to prevent vegetative overgrowth or lodging."
        )
    else:
        guidance.append(f"Nitrogen ({nitrogen:.1f} kg/ha) is within a balanced range; maintain split scheduling.")

    if p_status == "Low":
        guidance.append(
            f"Phosphorus ({phosphorus:.1f} kg/ha) is low ({p_low:.0f}-{p_high:.0f} typical). "
            "Basal phosphorus (e.g., DAP or single superphosphate) before sowing supports root development."
        )
    elif p_status == "High":
        guidance.append(f"Phosphorus ({phosphorus:.1f} kg/ha) is high; reduce basal phosphate doses this cycle.")
    else:
        guidance.append(f"Phosphorus ({phosphorus:.1f} kg/ha) is adequate for early root establishment.")

    if k_status == "Low":
        guidance.append(
            f"Potassium ({potassium:.1f} kg/ha) is low ({k_low:.0f}-{k_high:.0f} typical). "
            "Potash supplementation (e.g., MOP or organic ash/compost) can support grain filling and stress tolerance."
        )
    elif k_status == "High":
        guidance.append(f"Potassium ({potassium:.1f} kg/ha) is abundant; maintenance dosing is sufficient.")
    else:
        guidance.append(f"Potassium ({potassium:.1f} kg/ha) is balanced for crop vigor.")

    if soil_ph < 5.5:
        ph_status = "Acidic"
        guidance.append(f"Soil pH ({soil_ph:.2f}) is acidic; agricultural lime incorporation may improve nutrient availability.")
    elif soil_ph > 7.8:
        ph_status = "Alkaline"
        guidance.append(f"Soil pH ({soil_ph:.2f}) is alkaline; organic matter or gypsum amendment can help micronutrient uptake.")
    else:
        ph_status = "Balanced"
        guidance.append(f"Soil pH ({soil_ph:.2f}) is near neutral and favorable for nutrient uptake.")

    return {
        "statuses": {
            "Nitrogen": n_status,
            "Phosphorus": p_status,
            "Potassium": k_status,
            "Soil_pH": ph_status,
        },
        "low_nutrients": [name for name, st in [("Nitrogen", n_status), ("Phosphorus", p_status), ("Potassium", k_status)] if st == "Low"],
        "guidance": guidance,
    }


def analyze_irrigation(rainfall_mm: float, irrigation_type: str, crop: str) -> dict[str, Any]:
    """Analyze rainfall and irrigation method to generate water management suggestions."""
    prof = AGRONOMIC_PROFILES.get(crop, {})
    rain_low, rain_high = prof.get("rain", (500.0, 1200.0))
    demand = prof.get("water_demand", "Moderate")
    suggestions: list[str] = []

    if rainfall_mm < rain_low:
        status = "Moisture Deficit Risk"
        suggestions.append(
            f"Seasonal rainfall ({rainfall_mm:.0f} mm) is below {crop}'s typical range ({rain_low:.0f}-{rain_high:.0f} mm)."
        )
        if irrigation_type == "Rainfed":
            suggestions.append(
                "Rainfed farming faces high drought sensitivity here; consider mulching, rainwater harvesting, or supplemental irrigation during flowering/grain filling."
            )
        else:
            suggestions.append(
                f"Use {irrigation_type} irrigation strategically during critical growth stages (tillering/flowering) to bridge the moisture gap."
            )
    elif rainfall_mm > rain_high:
        status = "Excess Moisture / Drainage Focus"
        suggestions.append(
            f"High rainfall ({rainfall_mm:.0f} mm) exceeds typical {crop} demand ({rain_low:.0f}-{rain_high:.0f} mm). Ensure field drainage channels are clear to prevent root waterlogging."
        )
    else:
        status = "Adequate Rainfall Band"
        suggestions.append(
            f"Rainfall ({rainfall_mm:.0f} mm) aligns well with {crop}'s {demand.lower()} water demand."
        )

    if irrigation_type == "Drip":
        suggestions.append("Drip irrigation maximizes water-use efficiency and supports fertigation.")
    elif irrigation_type == "Sprinkler":
        suggestions.append("Sprinkler irrigation works well for uniform moisture; schedule early morning or evening to reduce evaporation.")
    elif irrigation_type in ("Canal", "Tube Well"):
        suggestions.append("Avoid over-flooding; alternate wetting and drying or scheduled intervals save water and energy.")

    return {
        "water_demand": demand,
        "status": status,
        "suggestions": suggestions,
    }


def analyze_sowing_window(crop: str, sowing_month: str, season: str) -> dict[str, Any]:
    """Provide general sowing-window information for the selected crop and month."""
    prof = AGRONOMIC_PROFILES.get(crop, {})
    ideal_months = prof.get("sowing_months", [])
    window_note = prof.get("window_note", "Verify optimal local sowing dates with district agricultural advisories.")

    if not ideal_months:
        status = "General Window"
        msg = f"Sowing in {sowing_month} ({season} season). {window_note}"
    elif sowing_month in ideal_months:
        status = "Optimal Sowing Window"
        msg = f"{sowing_month} falls inside the typical sowing window ({', '.join(ideal_months)}) for {crop}. {window_note}"
    else:
        status = "Off-Peak Sowing Window"
        msg = (
            f"{sowing_month} is outside the primary sowing months ({', '.join(ideal_months)}) for {crop}. "
            f"Yield may be affected by temperature or rainfall shifts. {window_note}"
        )

    return {
        "status": status,
        "ideal_months": ideal_months,
        "message": msg,
    }


def analyze_weather_risks(
    rainfall_mm: float,
    temperature_c: float,
    humidity: float,
    crop: str | None = None,
) -> list[dict[str, str]]:
    """Identify potential rainfall, temperature, and humidity weather risk alerts."""
    alerts: list[dict[str, str]] = []

    if rainfall_mm < 400:
        alerts.append(
            {
                "severity": "High",
                "title": "Low Rainfall / Drought Stress Warning",
                "detail": f"Rainfall ({rainfall_mm:.0f} mm) is very low. Soil moisture conservation and supplemental irrigation are critical.",
            }
        )
    elif rainfall_mm > 1800:
        alerts.append(
            {
                "severity": "High",
                "title": "Heavy Rainfall / Waterlogging Warning",
                "detail": f"Rainfall ({rainfall_mm:.0f} mm) is heavy. Inspect bunds and drainage furrows to avoid root asphyxiation and nutrient leaching.",
            }
        )

    if temperature_c > 36.0:
        alerts.append(
            {
                "severity": "High",
                "title": "High Temperature / Heat Stress Warning",
                "detail": f"Temperature ({temperature_c:.1f} °C) may cause pollen sterility or moisture stress. Irrigate during cooler hours.",
            }
        )
    elif temperature_c < 10.0:
        alerts.append(
            {
                "severity": "Medium",
                "title": "Low Temperature / Cold Stress Warning",
                "detail": f"Temperature ({temperature_c:.1f} °C) can slow germination and vegetative growth for warm-season crops.",
            }
        )

    if humidity > 85.0:
        alerts.append(
            {
                "severity": "Medium",
                "title": "High Humidity / Fungal & Pest Risk",
                "detail": f"Humidity ({humidity:.0f}%) favors foliar fungal diseases (blast, blight, mildew). Monitor crop canopy closely.",
            }
        )
    elif humidity < 30.0:
        alerts.append(
            {
                "severity": "Medium",
                "title": "Low Humidity / High Evapotranspiration Risk",
                "detail": f"Dry air ({humidity:.0f}% humidity) accelerates soil moisture loss; consider mulching.",
            }
        )

    if not alerts:
        crop_label = crop or "selected crop"
        alerts.append(
            {
                "severity": "Low",
                "title": "No Extreme Weather Alerts Detected",
                "detail": f"Rainfall ({rainfall_mm:.0f} mm), temperature ({temperature_c:.1f} °C), and humidity ({humidity:.0f}%) are within moderate operating ranges for {crop_label}.",
            }
        )

    return alerts
