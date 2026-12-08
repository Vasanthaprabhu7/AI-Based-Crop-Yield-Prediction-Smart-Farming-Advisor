"""Train, evaluate, compare, and persist crop yield regression pipelines."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline

from src.config import (
    CATEGORICAL_COLUMNS,
    DEFAULT_DATASET_PATH,
    DEFAULT_MODEL_PATH,
    NUMERIC_COLUMNS,
    TARGET_COLUMN,
)
from src.data_preprocessing import (
    build_preprocessor,
    load_or_create_dataset,
    prepare_train_test_split,
)

MIN_TRAINING_ROWS = 30


def validate_dataset_for_training(df: pd.DataFrame) -> tuple[bool, str]:
    """Ensure cleaned dataset has enough rows and target variation for reliable training."""
    if df is None or len(df) < MIN_TRAINING_ROWS:
        count = 0 if df is None else len(df)
        return (
            False,
            f"Dataset has only {count} valid rows after cleaning. At least {MIN_TRAINING_ROWS} rows are required to train and evaluate models.",
        )
    if float(df[TARGET_COLUMN].std()) < 1e-6:
        return False, "Target column Yield_Ton_Per_Hectare has zero variance; cannot train a regression model."
    return True, "Dataset is suitable for model training."


def train_and_evaluate_models(
    df: pd.DataFrame,
    model_path: Path = DEFAULT_MODEL_PATH,
    is_synthetic: bool = True,
    test_size: float = 0.2,
    random_state: int = 42,
    save_model: bool = True,
) -> dict[str, Any]:
    """Train Random Forest and Gradient Boosting pipelines, evaluate them, and save the best."""
    ok, validation_msg = validate_dataset_for_training(df)
    if not ok:
        raise ValueError(validation_msg)

    X_train, X_test, y_train, y_test = prepare_train_test_split(
        df, test_size=test_size, random_state=random_state
    )

    candidate_models = {
        "Random Forest Regressor": RandomForestRegressor(
            n_estimators=150,
            max_depth=16,
            min_samples_leaf=2,
            random_state=random_state,
            n_jobs=-1,
        ),
        "Gradient Boosting Regressor": GradientBoostingRegressor(
            n_estimators=150,
            learning_rate=0.08,
            max_depth=4,
            random_state=random_state,
        ),
    }

    results: list[dict[str, Any]] = []
    trained_pipelines: dict[str, Pipeline] = {}

    for name, estimator in candidate_models.items():
        # Build fresh preprocessor inside each pipeline so fitting occurs strictly on X_train
        pipeline = Pipeline(
            steps=[
                ("preprocessor", build_preprocessor()),
                ("regressor", estimator),
            ]
        )
        pipeline.fit(X_train, y_train)
        preds = pipeline.predict(X_test)

        mae = float(mean_absolute_error(y_test, preds))
        rmse = float(np.sqrt(mean_squared_error(y_test, preds)))
        r2 = float(r2_score(y_test, preds))

        results.append(
            {
                "Model": name,
                "MAE": round(mae, 4),
                "RMSE": round(rmse, 4),
                "R2": round(r2, 4),
            }
        )
        trained_pipelines[name] = pipeline

    # Select best valid model by highest R2, then lowest RMSE
    valid_results = [r for r in results if np.isfinite(r["R2"]) and np.isfinite(r["RMSE"])]
    if not valid_results:
        raise RuntimeError("No trained model produced finite evaluation metrics.")

    best_entry = max(valid_results, key=lambda r: (r["R2"], -r["RMSE"]))
    best_model_name = best_entry["Model"]
    best_pipeline = trained_pipelines[best_model_name]

    warning_msg = ""
    if best_entry["R2"] < 0.2:
        warning_msg = (
            f"Warning: Best model ({best_model_name}) achieved low R² ({best_entry['R2']:.3f}). "
            "Dataset may be too noisy or small for reliable yield estimation."
        )

    category_options = {
        col: sorted(df[col].dropna().astype(str).unique().tolist())
        for col in CATEGORICAL_COLUMNS
    }
    state_district_map = (
        df.groupby("State")["District"]
        .unique()
        .apply(lambda arr: sorted([str(x) for x in arr]))
        .to_dict()
    )
    numeric_summary = {
        col: {
            "min": float(df[col].min()),
            "median": float(df[col].median()),
            "max": float(df[col].max()),
        }
        for col in NUMERIC_COLUMNS
    }

    bundle = {
        "best_model_name": best_model_name,
        "pipeline": best_pipeline,
        "metrics": results,
        "best_metrics": best_entry,
        "feature_columns": CATEGORICAL_COLUMNS + NUMERIC_COLUMNS,
        "categorical_columns": CATEGORICAL_COLUMNS,
        "numeric_columns": NUMERIC_COLUMNS,
        "target_column": TARGET_COLUMN,
        "dataset_info": {
            "rows": int(len(df)),
            "train_rows": int(len(X_train)),
            "test_rows": int(len(X_test)),
            "is_synthetic": bool(is_synthetic),
            "trained_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
            "warning": warning_msg,
        },
        "category_options": category_options,
        "state_district_map": state_district_map,
        "numeric_summary": numeric_summary,
    }

    if save_model:
        model_path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(bundle, model_path)

    return bundle


def main() -> None:
    """CLI entry point to prepare the demonstration dataset and train/save the model."""
    df, report, is_synthetic = load_or_create_dataset(DEFAULT_DATASET_PATH)
    bundle = train_and_evaluate_models(df, model_path=DEFAULT_MODEL_PATH, is_synthetic=is_synthetic)
    print("Cleaning Report:", report)
    print("Model Evaluation Results:")
    for row in bundle["metrics"]:
        print(f"  - {row['Model']}: MAE={row['MAE']}, RMSE={row['RMSE']}, R2={row['R2']}")
    print(f"Saved best model ({bundle['best_model_name']}) to {DEFAULT_MODEL_PATH}")


if __name__ == "__main__":
    main()
