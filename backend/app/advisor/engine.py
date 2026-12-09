"""Smart Farming Advisor: Crop/Variety recommendation, Sowing, NPK, Irrigation, Alerts, What-If, Cost-Benefit."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from backend.app.ml.dataset import CROP_PROFILES

CROP_GUIDELINES: dict[str, dict[str, Any]] = {
    "Rice": {"ph": (5.5, 7.0), "rain": (1000.0, 2200.0), "temp": (20.0, 34.0), "n": (70, 140), "p": (30, 70), "k": (30, 70), "soils": ["Alluvial", "Clay", "Loamy"], "water": "High", "months": ["June", "July", "November", "December"]},
    "Wheat": {"ph": (6.0, 7.5), "rain": (350.0, 900.0), "temp": (12.0, 25.0), "n": (80, 145), "p": (35, 75), "k": (25, 60), "soils": ["Alluvial", "Loamy", "Clay"], "water": "Moderate", "months": ["November", "December"]},
    "Maize": {"ph": (5.8, 7.2), "rain": (500.0, 1100.0), "temp": (18.0, 32.0), "n": (75, 140), "p": (35, 70), "k": (30, 65), "soils": ["Loamy", "Alluvial", "Red"], "water": "Moderate", "months": ["June", "July", "January", "February"]},
    "Sugarcane": {"ph": (6.0, 7.8), "rain": (1000.0, 2000.0), "temp": (22.0, 35.0), "n": (120, 220), "p": (50, 100), "k": (60, 130), "soils": ["Alluvial", "Black", "Loamy"], "water": "High", "months": ["January", "February", "March", "October"]},
    "Cotton": {"ph": (6.2, 8.2), "rain": (500.0, 1050.0), "temp": (21.0, 35.0), "n": (60, 125), "p": (30, 65), "k": (30, 70), "soils": ["Black", "Alluvial", "Red"], "water": "Moderate", "months": ["May", "June", "July"]},
    "Groundnut": {"ph": (5.8, 7.0), "rain": (450.0, 900.0), "temp": (22.0, 33.0), "n": (20, 55), "p": (35, 75), "k": (30, 70), "soils": ["Sandy", "Red", "Loamy"], "water": "Low-Moderate", "months": ["June", "July", "December", "January"]},
    "Soybean": {"ph": (6.0, 7.0), "rain": (550.0, 1000.0), "temp": (20.0, 31.0), "n": (25, 60), "p": (40, 80), "k": (25, 60), "soils": ["Black", "Loamy"], "water": "Moderate", "months": ["June", "July"]},
    "Millet": {"ph": (5.5, 7.8), "rain": (250.0, 700.0), "temp": (24.0, 36.0), "n": (35, 80), "p": (20, 50), "k": (20, 55), "soils": ["Sandy", "Red", "Loamy"], "water": "Low", "months": ["June", "July", "October"]},
}


def _fit_score(val: float, low: float, high: float, scale: float) -> float:
    if low <= val <= high:
        return 1.0
    dist = (low - val) if val < low else (val - high)
    return float(np.exp(-((dist / max(scale, 1e-3)) ** 2)))


def recommend_crops_and_varieties(
    soil_type: str,
    soil_ph: float,
    nitrogen: float,
    phosphorus: float,
    potassium: float,
    rainfall_mm: float,
    temperature_c: float,
    humidity: float,
    df: pd.DataFrame | None = None,
    top_n: int = 5,
) -> list[dict[str, Any]]:
    """Rank crops and varieties using empirical dataset profiles and agronomic bounds."""
    empirical: dict[str, dict[str, Any]] = {}
    if df is not None and not df.empty:
        for crop_name, grp in df.groupby("Crop"):
            if len(grp) < 3:
                continue
            empirical[str(crop_name)] = {
                "avg_yield": round(float(grp["Yield_Ton_Per_Hectare"].mean()), 2),
                "top_variety": str(grp["Crop_Variety"].mode().iloc[0]) if "Crop_Variety" in grp.columns else "Standard",
            }

    results: list[dict[str, Any]] = []
    for crop, g in CROP_GUIDELINES.items():
        ph_s = _fit_score(soil_ph, *g["ph"], scale=1.0)
        rain_s = _fit_score(rainfall_mm, *g["rain"], scale=350.0)
        temp_s = _fit_score(temperature_c, *g["temp"], scale=6.0)
        n_s = _fit_score(nitrogen, *g["n"], scale=45.0)
        p_s = _fit_score(phosphorus, *g["p"], scale=25.0)
        k_s = _fit_score(potassium, *g["k"], scale=35.0)
        soil_s = 1.0 if soil_type in g["soils"] else 0.45
        hum_s = 1.0 if 35 <= humidity <= 88 else 0.7

        score = (0.24 * rain_s + 0.22 * temp_s + 0.18 * soil_s + 0.16 * ph_s + 0.14 * ((n_s + p_s + k_s) / 3.0) + 0.06 * hum_s) * 100.0
        varieties = CROP_PROFILES.get(crop, {}).get("varieties", ["Standard"])

        reasons = []
        if soil_type in g["soils"]:
            reasons.append(f"{soil_type} soil matches typical {crop} cultivation")
        else:
            reasons.append(f"prefers {', '.join(g['soils'])} soils over {soil_type}")
        if g["rain"][0] <= rainfall_mm <= g["rain"][1]:
            reasons.append(f"rainfall ({rainfall_mm:.0f} mm) fits {g['rain'][0]:.0f}-{g['rain'][1]:.0f} mm band")
        if g["temp"][0] <= temperature_c <= g["temp"][1]:
            reasons.append(f"temperature ({temperature_c:.1f}°C) is within {g['temp'][0]:.0f}-{g['temp'][1]:.0f}°C")

        results.append(
            {
                "crop": crop,
                "recommended_varieties": varieties,
                "suitability_score": round(score, 1),
                "reason": "; ".join(reasons),
                "suitable_soil": f"Soils: {', '.join(g['soils'])} | Ideal pH: {g['ph'][0]:.1f}-{g['ph'][1]:.1f}",
                "water_demand": g["water"],
                "dataset_avg_yield_t_ha": empirical.get(crop, {}).get("avg_yield"),
                "advisory_notice": "Preliminary guideline based on dataset patterns and general agronomic ranges; verify locally.",
            }
        )

    results.sort(key=lambda r: r["suitability_score"], reverse=True)
    return results[:top_n]


def build_fertilizer_guidance(nitrogen: float, phosphorus: float, potassium: float, soil_ph: float, crop: str) -> dict[str, Any]:
    """Generate NPK and pH advisory guidance without prescribing unverified fixed chemical doses."""
    g = CROP_GUIDELINES.get(crop, CROP_GUIDELINES["Rice"])

    def _status(v: float, lo: float, hi: float) -> str:
        return "Low" if v < lo else ("High" if v > hi else "Optimal")

    n_st = _status(nitrogen, *g["n"])
    p_st = _status(phosphorus, *g["p"])
    k_st = _status(potassium, *g["k"])
    ph_st = "Acidic" if soil_ph < 5.5 else ("Alkaline" if soil_ph > 7.8 else "Balanced")

    notes = []
    if n_st == "Low":
        notes.append(f"Nitrogen ({nitrogen:.1f} kg/ha) is below typical {crop} range ({g['n'][0]}-{g['n'][1]}). Plan split nitrogen top-dressing after local soil lab confirmation.")
    elif n_st == "High":
        notes.append(f"Nitrogen ({nitrogen:.1f} kg/ha) is high; avoid excess urea to prevent lodging and nitrate leaching.")
    else:
        notes.append(f"Nitrogen ({nitrogen:.1f} kg/ha) is within balanced range ({g['n'][0]}-{g['n'][1]}).")

    if p_st == "Low":
        notes.append(f"Phosphorus ({phosphorus:.1f} kg/ha) is low ({g['p'][0]}-{g['p'][1]}); basal phosphate placement supports early rooting.")
    else:
        notes.append(f"Phosphorus ({phosphorus:.1f} kg/ha) is {p_st.lower()} for early establishment.")

    if k_st == "Low":
        notes.append(f"Potassium ({potassium:.1f} kg/ha) is low ({g['k'][0]}-{g['k'][1]}); potash supplementation aids grain filling and drought resilience.")
    else:
        notes.append(f"Potassium ({potassium:.1f} kg/ha) is {k_st.lower()} for crop vigor.")

    if ph_st == "Acidic":
        notes.append(f"Soil pH ({soil_ph:.2f}) is acidic; evaluate agricultural lime amendment based on buffer pH test.")
    elif ph_st == "Alkaline":
        notes.append(f"Soil pH ({soil_ph:.2f}) is alkaline; organic compost or gypsum can improve micronutrient availability.")
    else:
        notes.append(f"Soil pH ({soil_ph:.2f}) supports balanced nutrient availability.")

    return {
        "statuses": {"nitrogen": n_st, "phosphorus": p_st, "potassium": k_st, "soil_ph": ph_st},
        "guidance": notes,
        "assumption_note": "Advisory ranges reflect general agronomic reference bands; follow State Agricultural University / Soil Health Card dosage tables.",
    }


def build_irrigation_guidance(rainfall_mm: float, temperature_c: float, irrigation_type: str, crop: str) -> dict[str, Any]:
    """Generate irrigation scheduling guidance."""
    g = CROP_GUIDELINES.get(crop, CROP_GUIDELINES["Rice"])
    r_lo, r_hi = g["rain"]
    tips = []
    if rainfall_mm < r_lo:
        status = "Supplemental Irrigation Needed"
        tips.append(f"Rainfall ({rainfall_mm:.0f} mm) is below {crop} reference range ({r_lo:.0f}-{r_hi:.0f} mm). Prioritize moisture during flowering and grain filling.")
    elif rainfall_mm > r_hi:
        status = "Drainage Management Priority"
        tips.append(f"Rainfall ({rainfall_mm:.0f} mm) exceeds typical {crop} demand ({r_lo:.0f}-{r_hi:.0f} mm). Keep surface drainage channels open.")
    else:
        status = "Adequate Seasonal Moisture"
        tips.append(f"Rainfall ({rainfall_mm:.0f} mm) aligns with {crop}'s {g['water'].lower()} water demand.")

    if temperature_c > 34:
        tips.append("Elevated evapotranspiration expected above 34°C; schedule irrigation early morning or late evening.")
    if irrigation_type == "Drip":
        tips.append("Drip method supports precision moisture control and split fertigation.")
    elif irrigation_type == "Rainfed":
        tips.append("Rainfed system: apply organic mulching and rainwater harvesting ridges to buffer dry spells.")
    return {"status": status, "water_demand": g["water"], "suggestions": tips}


def build_sowing_guidance(crop: str, sowing_month: str, season: str) -> dict[str, Any]:
    g = CROP_GUIDELINES.get(crop, CROP_GUIDELINES["Rice"])
    ideal = g["months"]
    optimal = sowing_month in ideal
    return {
        "status": "Optimal Window" if optimal else "Off-Peak Window",
        "ideal_months": ideal,
        "message": (
            f"{sowing_month} aligns with typical sowing window ({', '.join(ideal)}) for {crop} ({season})."
            if optimal
            else f"{sowing_month} is outside primary sowing months ({', '.join(ideal)}) for {crop}; monitor local monsoon/temperature forecasts."
        ),
    }


def build_weather_risk_alerts(rainfall_mm: float, temperature_c: float, humidity: float, dry_spell_days: float = 7.0) -> list[dict[str, str]]:
    """Distinguish detected input thresholds vs potential weather/pest risks."""
    alerts: list[dict[str, str]] = []
    if rainfall_mm < 400:
        alerts.append({"severity": "High", "category": "Detected Condition", "title": "Drought / Moisture Deficit Alert", "detail": f"Low rainfall input ({rainfall_mm:.0f} mm) indicates high moisture stress risk."})
    if rainfall_mm > 1800:
        alerts.append({"severity": "High", "category": "Detected Condition", "title": "Heavy Rainfall / Waterlogging Risk", "detail": f"Heavy rainfall ({rainfall_mm:.0f} mm) increases waterlogging and nutrient leaching risk."})
    if temperature_c > 36:
        alerts.append({"severity": "High", "category": "Detected Condition", "title": "Heat Stress Alert", "detail": f"High temperature ({temperature_c:.1f}°C) may impair pollination and grain set."})
    if dry_spell_days >= 14:
        alerts.append({"severity": "Medium", "category": "Potential Risk", "title": "Extended Dry Spell Risk", "detail": f"{dry_spell_days:.0f} dry-spell days increase supplemental irrigation urgency."})
    if humidity > 84:
        alerts.append({"severity": "Medium", "category": "Potential Risk", "title": "Fungal & Pest Risk", "detail": f"High humidity ({humidity:.0f}%) favors foliar fungal diseases; inspect canopy regularly."})
    if not alerts:
        alerts.append({"severity": "Low", "category": "Normal Band", "title": "No Severe Weather Alerts", "detail": "Entered rainfall, temperature, and humidity fall within moderate operating bands."})
    return alerts


def compute_cost_benefit(
    predicted_yield_t_ha: float,
    area_hectares: float,
    crop_price_per_tonne: float,
    fertilizer_cost_per_ha: float,
    irrigation_cost_per_ha: float,
    other_input_cost_per_ha: float,
) -> dict[str, Any]:
    """Compute configurable financial estimate without inventing market prices."""
    total_production = round(predicted_yield_t_ha * area_hectares, 2)
    gross_revenue = round(total_production * crop_price_per_tonne, 2)
    total_fert = round(fertilizer_cost_per_ha * area_hectares, 2)
    total_irr = round(irrigation_cost_per_ha * area_hectares, 2)
    total_other = round(other_input_cost_per_ha * area_hectares, 2)
    total_cost = round(total_fert + total_irr + total_other, 2)
    net_benefit = round(gross_revenue - total_cost, 2)
    roi_pct = round((net_benefit / total_cost * 100.0) if total_cost > 0 else 0.0, 1)

    return {
        "total_production_tonnes": total_production,
        "gross_revenue": gross_revenue,
        "fertilizer_cost_total": total_fert,
        "irrigation_cost_total": total_irr,
        "other_cost_total": total_other,
        "total_input_cost": total_cost,
        "estimated_net_benefit": net_benefit,
        "estimated_roi_percent": roi_pct,
        "disclaimer": "Financial figures are scenario estimates calculated directly from user-configured prices and costs.",
    }
