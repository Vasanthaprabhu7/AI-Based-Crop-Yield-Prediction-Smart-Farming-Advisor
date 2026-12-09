"""Model loading, prediction with conformal prediction intervals, and SHAP explainability."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
import shap

from backend.app.config import DEFAULT_MODEL_BUNDLE_PATH
from backend.app.ml.preprocessing import FEATURE_INPUT_COLUMNS
from backend.app.ml.train_pipeline import _extract_feature_names, train_all_models

_CACHED_BUNDLE: dict[str, Any] | None = None


def get_model_bundle(force_reload: bool = False, model_path: Path = DEFAULT_MODEL_BUNDLE_PATH) -> dict[str, Any]:
    """Load persisted model bundle from disk or train on first startup if absent."""
    global _CACHED_BUNDLE
    if _CACHED_BUNDLE is not None and not force_reload:
        return _CACHED_BUNDLE

    if not model_path.exists():
        _CACHED_BUNDLE = train_all_models(run_optuna=False, train_lstm=True, model_path=model_path)
        return _CACHED_BUNDLE

    _CACHED_BUNDLE = joblib.load(model_path)
    return _CACHED_BUNDLE


def _humanize_and_group_shap(
    feature_names: list[str],
    shap_vals: np.ndarray,
    row: dict[str, Any],
) -> list[dict[str, Any]]:
    """Aggregate one-hot SHAP attributions into farmer-friendly factor keys with context values."""
    grouped: dict[str, float] = {}

    def _add(key: str, val: float) -> None:
        grouped[key] = grouped.get(key, 0.0) + float(val)

    for raw_name, val in zip(feature_names, shap_vals):
        if raw_name.startswith("Crop_Variety_"):
            _add("crop_variety", val)
        elif raw_name.startswith("Crop_"):
            _add("crop", val)
        elif raw_name.startswith("Season_"):
            _add("season", val)
        elif raw_name.startswith("Soil_Type_"):
            _add("soil_type", val)
        elif raw_name.startswith("Irrigation_"):
            _add("irrigation", val)
        elif raw_name.startswith("Fertilizer_Used_"):
            _add("fertilizer", val)
        elif raw_name.startswith("Sowing_Month_"):
            _add("sowing_month", val)
        elif raw_name.startswith("State_") or raw_name.startswith("District_"):
            _add("location", val)
        elif raw_name in ("Rainfall_mm", "Rainfall_Deficit"):
            _add("rainfall", val)
        elif raw_name in ("Temperature_C", "Growing_Degree_Days"):
            _add("temperature", val)
        elif raw_name in ("Dry_Spell_Days", "Dry_Spell_Length"):
            _add("dry_spell", val)
        elif raw_name in ("Nitrogen", "Phosphorus", "Potassium", "Organic_Carbon", "Soil_Fertility_Index"):
            _add("soil_fertility", val)
        elif raw_name in ("Humidity", "Solar_Radiation", "Seasonal_Weather_Score"):
            _add("weather_humidity", val)
        elif raw_name == "Soil_pH":
            _add("soil_ph", val)
        elif raw_name == "NDVI":
            _add("ndvi", val)
        elif raw_name == "Area_Hectares":
            _add("area", val)

    value_labels = {
        "crop": str(row["Crop"]),
        "crop_variety": str(row["Crop_Variety"]),
        "season": str(row["Season"]),
        "soil_type": str(row["Soil_Type"]),
        "irrigation": str(row["Irrigation"]),
        "fertilizer": str(row["Fertilizer_Used"]),
        "sowing_month": str(row["Sowing_Month"]),
        "location": f"{row['District']}, {row['State']}",
        "rainfall": f"{row['Rainfall_mm']:.0f} mm",
        "temperature": f"{row['Temperature_C']:.1f} °C",
        "dry_spell": f"{row['Dry_Spell_Days']:.0f} days",
        "soil_fertility": f"N:{row['Nitrogen']:.0f} P:{row['Phosphorus']:.0f} K:{row['Potassium']:.0f}",
        "weather_humidity": f"{row['Humidity']:.0f}% humidity",
        "soil_ph": f"pH {row['Soil_pH']:.1f}",
        "ndvi": f"{row['NDVI']:.2f}",
        "area": f"{row['Area_Hectares']:.1f} ha",
    }

    pairs = []
    for key, sval in grouped.items():
        if abs(sval) < 0.01:
            continue
        pairs.append(
            {
                "feature": key,
                "display_value": value_labels.get(key, ""),
                "shap_value": round(float(sval), 2),
                "direction": "increases_yield" if sval >= 0 else "decreases_yield",
            }
        )
    pairs.sort(key=lambda item: abs(item["shap_value"]), reverse=True)
    return pairs[:8]


def _compute_shap_contributions(
    pipeline,
    input_df: pd.DataFrame,
    row: dict[str, Any],
    fallback_importances: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Compute per-prediction SHAP feature contributions grouped into plain farming factors."""
    prep = pipeline.named_steps["preprocessor"]
    reg = pipeline.named_steps["regressor"]
    feature_names = _extract_feature_names(prep)
    x_proc = prep.transform(input_df)

    try:
        if hasattr(reg, "feature_importances_"):
            explainer = shap.TreeExplainer(reg)
            shap_vals = np.asarray(explainer.shap_values(x_proc)).ravel()
        elif hasattr(reg, "coef_"):
            shap_vals = (np.asarray(reg.coef_).ravel() * x_proc[0]).ravel()
        else:
            xgb_est = getattr(reg, "named_estimators_", {}).get("xgb")
            if xgb_est is not None:
                explainer = shap.TreeExplainer(xgb_est)
                shap_vals = np.asarray(explainer.shap_values(x_proc)).ravel()
            else:
                raise RuntimeError("No tree or linear explainer available.")

        return _humanize_and_group_shap(feature_names, shap_vals, row)
    except Exception:
        return [
            {
                "feature": item["feature"],
                "display_value": "",
                "shap_value": round(float(item["importance"]), 2),
                "direction": "increases_yield",
            }
            for item in fallback_importances[:6]
        ]


def run_prediction(
    payload: dict[str, Any],
    model_override: str | None = None,
    bundle: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Run crop yield prediction, conformal 90% interval, total production, and SHAP breakdown."""
    if bundle is None:
        bundle = get_model_bundle()

    model_name = model_override if (model_override and model_override in bundle.get("pipelines", {})) else bundle["best_model_name"]
    pipeline = bundle["pipelines"][model_name]

    row = {
        "State": payload["state"],
        "District": payload["district"],
        "Crop": payload["crop"],
        "Crop_Variety": payload.get("crop_variety", "Standard"),
        "Season": payload["season"],
        "Soil_Type": payload["soil_type"],
        "Soil_pH": float(payload["soil_ph"]),
        "Nitrogen": float(payload["nitrogen"]),
        "Phosphorus": float(payload["phosphorus"]),
        "Potassium": float(payload["potassium"]),
        "Organic_Carbon": float(payload.get("organic_carbon", 0.65)),
        "Rainfall_mm": float(payload["rainfall_mm"]),
        "Temperature_C": float(payload["temperature_c"]),
        "Humidity": float(payload["humidity"]),
        "Solar_Radiation": float(payload.get("solar_radiation", 18.5)),
        "NDVI": float(payload.get("ndvi", 0.58)),
        "Dry_Spell_Days": float(payload.get("dry_spell_days", max(0.0, 16.0 - float(payload["rainfall_mm"]) / 130.0))),
        "Area_Hectares": float(payload["area_hectares"]),
        "Irrigation": payload["irrigation"],
        "Fertilizer_Used": payload["fertilizer_used"],
        "Sowing_Month": payload["sowing_month"],
        "Year": int(payload.get("year", 2026)),
    }

    input_df = pd.DataFrame([row])[FEATURE_INPUT_COLUMNS]
    pred_yield = max(0.05, round(float(pipeline.predict(input_df)[0]), 2))

    q90 = float(bundle.get("conformal_q90", {}).get(model_name, 3.0))
    interval_low = max(0.05, round(pred_yield - q90, 2))
    interval_high = round(pred_yield + q90, 2)
    area = float(row["Area_Hectares"])
    total_prod = round(pred_yield * area, 2)

    shap_drivers = _compute_shap_contributions(pipeline, input_df, row, bundle.get("feature_importances", []))

    return {
        "predicted_yield_t_ha": pred_yield,
        "prediction_interval_90": {
            "low_t_ha": interval_low,
            "high_t_ha": interval_high,
            "method": "Split-conformal 90% empirical calibration",
        },
        "total_production_tonnes": total_prod,
        "area_hectares": area,
        "crop": row["Crop"],
        "crop_variety": row["Crop_Variety"],
        "district": row["District"],
        "state": row["State"],
        "model_used": model_name,
        "model_version": bundle.get("version_tag", "v1"),
        "is_synthetic_model": bool(bundle.get("dataset_info", {}).get("is_synthetic", True)),
        "prediction_date": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "shap_drivers": shap_drivers,
        "normalized_inputs": row,
    }
