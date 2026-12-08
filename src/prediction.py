"""Model loading, input validation, crop yield prediction, and SQLite history storage."""

from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any

import joblib
import pandas as pd

from src.config import (
    CATEGORICAL_COLUMNS,
    DEFAULT_MODEL_PATH,
    HISTORY_DB_PATH,
    NUMERIC_BOUNDS,
    NUMERIC_COLUMNS,
)


def load_model_bundle(model_path: Path = DEFAULT_MODEL_PATH) -> dict[str, Any]:
    """Load saved preprocessing + regression pipeline bundle from disk."""
    if not model_path.exists():
        raise FileNotFoundError(
            f"Trained model file not found at '{model_path}'. Please train the model first."
        )
    bundle = joblib.load(model_path)
    if not isinstance(bundle, dict) or "pipeline" not in bundle:
        raise ValueError("Saved model bundle is invalid or corrupted.")
    return bundle


def validate_prediction_inputs(inputs: dict[str, Any]) -> tuple[bool, list[str], dict[str, Any]]:
    """Validate and normalize user inputs before calling the ML pipeline."""
    errors: list[str] = []
    cleaned: dict[str, Any] = {}

    for col in CATEGORICAL_COLUMNS:
        val = inputs.get(col)
        if val is None or str(val).strip() == "":
            errors.append(f"'{col}' cannot be empty.")
        else:
            cleaned[col] = str(val).strip()

    for col in NUMERIC_COLUMNS:
        raw_val = inputs.get(col)
        if raw_val is None or str(raw_val).strip() == "":
            errors.append(f"'{col}' is required.")
            continue
        try:
            num_val = float(raw_val)
        except (TypeError, ValueError):
            errors.append(f"'{col}' must be a valid number.")
            continue

        low, high = NUMERIC_BOUNDS[col]
        if num_val < low or num_val > high:
            errors.append(f"'{col}' must be between {low} and {high} (got {num_val}).")
        else:
            cleaned[col] = num_val

    return len(errors) == 0, errors, cleaned


def predict_crop_yield(
    inputs: dict[str, Any],
    bundle: dict[str, Any] | None = None,
    model_path: Path = DEFAULT_MODEL_PATH,
) -> dict[str, Any]:
    """Validate inputs, run the trained pipeline, and return yield and total production."""
    if bundle is None:
        bundle = load_model_bundle(model_path=model_path)

    is_valid, errors, cleaned = validate_prediction_inputs(inputs)
    if not is_valid:
        raise ValueError(" | ".join(errors))

    feature_cols = bundle.get("feature_columns", CATEGORICAL_COLUMNS + NUMERIC_COLUMNS)
    input_df = pd.DataFrame([cleaned])[feature_cols]

    raw_pred = float(bundle["pipeline"].predict(input_df)[0])
    predicted_yield = round(max(0.05, raw_pred), 2)
    area = float(cleaned["Area_Hectares"])
    total_production = round(predicted_yield * area, 2)

    return {
        "predicted_yield_t_ha": predicted_yield,
        "total_production_tonnes": total_production,
        "crop": cleaned["Crop"],
        "state": cleaned["State"],
        "district": cleaned["District"],
        "area_hectares": area,
        "model_name": bundle.get("best_model_name", "Unknown Model"),
        "is_synthetic_model": bool(bundle.get("dataset_info", {}).get("is_synthetic", True)),
        "inputs": cleaned,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }


def init_history_db(db_path: Path = HISTORY_DB_PATH) -> None:
    """Create the SQLite predictions history table if it does not exist."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS prediction_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                state TEXT NOT NULL,
                district TEXT NOT NULL,
                crop TEXT NOT NULL,
                season TEXT NOT NULL,
                area_hectares REAL NOT NULL,
                predicted_yield REAL NOT NULL,
                total_production REAL NOT NULL,
                model_name TEXT NOT NULL
            )
            """
        )
        conn.commit()


def save_prediction_to_db(result: dict[str, Any], db_path: Path = HISTORY_DB_PATH) -> None:
    """Persist a prediction record to the optional SQLite history database."""
    init_history_db(db_path)
    inputs = result["inputs"]
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            INSERT INTO prediction_history (
                created_at, state, district, crop, season,
                area_hectares, predicted_yield, total_production, model_name
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                result["timestamp"],
                inputs["State"],
                inputs["District"],
                inputs["Crop"],
                inputs["Season"],
                float(inputs["Area_Hectares"]),
                float(result["predicted_yield_t_ha"]),
                float(result["total_production_tonnes"]),
                result["model_name"],
            ),
        )
        conn.commit()


def load_prediction_history(limit: int = 20, db_path: Path = HISTORY_DB_PATH) -> pd.DataFrame:
    """Fetch recent prediction records from SQLite history."""
    if not db_path.exists():
        return pd.DataFrame()
    init_history_db(db_path)
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(
            f"SELECT created_at, state, district, crop, season, area_hectares, predicted_yield, total_production, model_name FROM prediction_history ORDER BY id DESC LIMIT {int(limit)}",
            conn,
        )
