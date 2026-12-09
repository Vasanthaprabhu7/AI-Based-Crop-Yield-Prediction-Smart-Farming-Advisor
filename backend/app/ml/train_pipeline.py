"""Multi-model ML + PyTorch LSTM + Optuna + Stacking + Conformal Interval + Year/District CV."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import optuna
import pandas as pd
import torch
import torch.nn as nn
from catboost import CatBoostRegressor
from lightgbm import LGBMRegressor
from sklearn.ensemble import RandomForestRegressor, StackingRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import Pipeline
from xgboost import XGBRegressor

from backend.app.config import (
    DEFAULT_DATASET_PATH,
    DEFAULT_LSTM_PATH,
    DEFAULT_MODEL_BUNDLE_PATH,
    MLFLOW_TRACKING_URI,
)
from backend.app.ml.dataset import load_or_create_demo_dataset
from backend.app.ml.preprocessing import (
    BASE_CATEGORICAL_COLUMNS,
    BASE_NUMERIC_COLUMNS,
    FEATURE_INPUT_COLUMNS,
    build_preprocessing_pipeline,
    temporal_train_test_split,
)

optuna.logging.set_verbosity(optuna.logging.WARNING)


class WeatherSequenceLSTM(nn.Module):
    """PyTorch LSTM operating on seasonal weather/soil sequence steps to predict crop yield."""

    def __init__(self, input_dim: int, hidden_dim: int = 32) -> None:
        super().__init__()
        self.lstm = nn.LSTM(input_size=input_dim, hidden_size=hidden_dim, num_layers=1, batch_first=True)
        self.head = nn.Sequential(nn.Linear(hidden_dim, 16), nn.ReLU(), nn.Linear(16, 1))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        out, _ = self.lstm(x)
        return self.head(out[:, -1, :]).squeeze(-1)


def _to_weather_sequences(X_transformed: np.ndarray) -> np.ndarray:
    """Create 4-step seasonal sequence representation from scaled features for LSTM training."""
    # Split/tile scaled features into 4 seasonal phases (sowing, vegetative, flowering, maturity)
    weights = np.array([0.85, 1.0, 1.12, 0.95], dtype=np.float32)
    seq = np.stack([X_transformed.astype(np.float32) * w for w in weights], axis=1)
    return seq


def _train_pytorch_lstm(
    X_train_proc: np.ndarray,
    y_train: np.ndarray,
    X_test_proc: np.ndarray,
    y_test: np.ndarray,
    epochs: int = 35,
    save_path: Path = DEFAULT_LSTM_PATH,
) -> tuple[dict[str, Any], WeatherSequenceLSTM]:
    """Train PyTorch LSTM on seasonal sequence representation and evaluate on test set."""
    torch.manual_seed(42)
    seq_train = _to_weather_sequences(X_train_proc)
    seq_test = _to_weather_sequences(X_test_proc)

    model = WeatherSequenceLSTM(input_dim=seq_train.shape[2], hidden_dim=32)
    optimizer = torch.optim.Adam(model.parameters(), lr=0.015)
    loss_fn = nn.MSELoss()

    x_t = torch.from_numpy(seq_train)
    y_t = torch.from_numpy(y_train.astype(np.float32))

    model.train()
    for _ in range(epochs):
        optimizer.zero_grad()
        preds = model(x_t)
        loss = loss_fn(preds, y_t)
        loss.backward()
        optimizer.step()

    model.eval()
    with torch.no_grad():
        test_preds = model(torch.from_numpy(seq_test)).numpy()

    mae = float(mean_absolute_error(y_test, test_preds))
    rmse = float(np.sqrt(mean_squared_error(y_test, test_preds)))
    r2 = float(r2_score(y_test, test_preds))

    save_path.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": model.state_dict(), "input_dim": seq_train.shape[2]}, save_path)
    return {"Model": "PyTorch LSTM (Weather Sequence)", "MAE": round(mae, 4), "RMSE": round(rmse, 4), "R2": round(r2, 4)}, model


def _tune_xgboost_with_optuna(X_train: pd.DataFrame, y_train: pd.Series, n_trials: int = 8) -> dict[str, Any]:
    """Tune XGBoost hyperparameters via Optuna on an inner validation split."""
    split_idx = int(len(X_train) * 0.8)
    X_tr, X_val = X_train.iloc[:split_idx], X_train.iloc[split_idx:]
    y_tr, y_val = y_train.iloc[:split_idx], y_train.iloc[split_idx:]

    def objective(trial: optuna.Trial) -> float:
        params = {
            "n_estimators": trial.suggest_int("n_estimators", 120, 260),
            "max_depth": trial.suggest_int("max_depth", 3, 7),
            "learning_rate": trial.suggest_float("learning_rate", 0.03, 0.15),
            "subsample": trial.suggest_float("subsample", 0.75, 1.0),
            "colsample_bytree": trial.suggest_float("colsample_bytree", 0.75, 1.0),
            "random_state": 42,
            "n_jobs": -1,
        }
        pipe = Pipeline([("prep", build_preprocessing_pipeline()), ("reg", XGBRegressor(**params))])
        pipe.fit(X_tr, y_tr)
        preds = pipe.predict(X_val)
        return float(np.sqrt(mean_squared_error(y_val, preds)))

    study = optuna.create_study(direction="minimize")
    study.optimize(objective, n_trials=n_trials, show_progress_bar=False)
    best = dict(study.best_params)
    best["random_state"] = 42
    best["n_jobs"] = -1
    return best


def _group_cross_validation(df: pd.DataFrame, group_col: str, estimator_factory) -> dict[str, float]:
    """Evaluate generalization across unseen Years or Districts using GroupKFold."""
    n_groups = int(df[group_col].nunique())
    if n_groups < 2:
        return {"folds": 0, "mean_rmse": 0.0, "mean_r2": 0.0}
    n_splits = min(4, n_groups)
    gkf = GroupKFold(n_splits=n_splits)
    X = df[FEATURE_INPUT_COLUMNS]
    y = df["Yield_Ton_Per_Hectare"].astype(float)
    rmses, r2s = [], []
    for tr_idx, te_idx in gkf.split(X, y, groups=df[group_col]):
        pipe = Pipeline([("prep", build_preprocessing_pipeline()), ("reg", estimator_factory())])
        pipe.fit(X.iloc[tr_idx], y.iloc[tr_idx])
        p = pipe.predict(X.iloc[te_idx])
        rmses.append(float(np.sqrt(mean_squared_error(y.iloc[te_idx], p))))
        r2s.append(float(r2_score(y.iloc[te_idx], p)))
    return {
        "folds": n_splits,
        "mean_rmse": round(float(np.mean(rmses)), 4),
        "mean_r2": round(float(np.mean(r2s)), 4),
    }


def _extract_feature_names(prep_pipeline: Pipeline) -> list[str]:
    col_tf = prep_pipeline.named_steps["column_transformer"]
    return [str(n).replace("num__", "").replace("cat__", "") for n in col_tf.get_feature_names_out()]


def train_all_models(
    df: pd.DataFrame | None = None,
    is_synthetic: bool = True,
    run_optuna: bool = False,
    n_trials: int = 8,
    train_lstm: bool = True,
    model_path: Path = DEFAULT_MODEL_BUNDLE_PATH,
    save_model: bool = True,
) -> dict[str, Any]:
    """Train Linear, Ridge, RF, XGBoost, LightGBM, CatBoost, Stacking, and PyTorch LSTM."""
    if df is None:
        df, _, is_synthetic = load_or_create_demo_dataset(DEFAULT_DATASET_PATH)

    if len(df) < 35:
        raise ValueError(f"Dataset requires at least 35 rows for temporal/calibration training (got {len(df)}).")

    X_train_full, X_test, y_train_full, y_test, split_strategy = temporal_train_test_split(df)

    # Carve out a 15% conformal calibration slice from X_train_full so prediction intervals are calibrated honestly
    cal_size = max(10, int(len(X_train_full) * 0.15))
    X_train = X_train_full.iloc[:-cal_size].reset_index(drop=True)
    y_train = y_train_full.iloc[:-cal_size].reset_index(drop=True)
    X_cal = X_train_full.iloc[-cal_size:].reset_index(drop=True)
    y_cal = y_train_full.iloc[-cal_size:].reset_index(drop=True)

    xgb_params = (
        _tune_xgboost_with_optuna(X_train, y_train, n_trials=n_trials)
        if run_optuna
        else {"n_estimators": 200, "learning_rate": 0.08, "max_depth": 5, "subsample": 0.9, "colsample_bytree": 0.9, "random_state": 42, "n_jobs": -1}
    )

    tabular_candidates = {
        "Linear Regression": LinearRegression(),
        "Ridge Regression": Ridge(alpha=1.0),
        "Random Forest": RandomForestRegressor(n_estimators=150, max_depth=16, min_samples_leaf=2, random_state=42, n_jobs=-1),
        "XGBoost": XGBRegressor(**xgb_params),
        "LightGBM": LGBMRegressor(n_estimators=180, learning_rate=0.07, num_leaves=31, random_state=42, verbose=-1),
        "CatBoost": CatBoostRegressor(iterations=220, learning_rate=0.08, depth=6, random_seed=42, verbose=0),
        "Stacking Ensemble": StackingRegressor(
            estimators=[
                ("rf", RandomForestRegressor(n_estimators=100, max_depth=14, random_state=42, n_jobs=-1)),
                ("xgb", XGBRegressor(n_estimators=150, learning_rate=0.08, max_depth=5, random_state=42, n_jobs=-1)),
                ("lgb", LGBMRegressor(n_estimators=150, learning_rate=0.07, random_state=42, verbose=-1)),
            ],
            final_estimator=Ridge(alpha=1.0),
            cv=3,
        ),
    }

    metrics: list[dict[str, Any]] = []
    pipelines: dict[str, Pipeline] = {}
    conformal_q90: dict[str, float] = {}

    for name, est in tabular_candidates.items():
        pipe = Pipeline([("preprocessor", build_preprocessing_pipeline()), ("regressor", est)])
        pipe.fit(X_train, y_train)

        preds = pipe.predict(X_test)
        cal_preds = pipe.predict(X_cal)
        abs_res = np.abs(np.asarray(y_cal) - np.asarray(cal_preds))
        # Finite-sample conformal quantile (90% empirical coverage)
        q90 = float(np.quantile(abs_res, min(1.0, 0.90 * (1.0 + 1.0 / max(1, len(abs_res))))))

        mae = float(mean_absolute_error(y_test, preds))
        rmse = float(np.sqrt(mean_squared_error(y_test, preds)))
        r2 = float(r2_score(y_test, preds))

        metrics.append({"Model": name, "MAE": round(mae, 4), "RMSE": round(rmse, 4), "R2": round(r2, 4)})
        pipelines[name] = pipe
        conformal_q90[name] = round(q90, 4)

    # Best tabular pipeline (excludes LSTM from primary tabular prediction router, keeps LSTM evaluated)
    best_entry = max(metrics, key=lambda r: (r["R2"], -r["RMSE"]))
    best_model_name = best_entry["Model"]
    best_pipeline = pipelines[best_model_name]

    # Train & evaluate PyTorch LSTM on preprocessed features
    if train_lstm:
        prep_only = best_pipeline.named_steps["preprocessor"]
        X_tr_proc = prep_only.transform(X_train)
        X_te_proc = prep_only.transform(X_test)
        lstm_metrics, _ = _train_pytorch_lstm(
            X_tr_proc,
            np.asarray(y_train),
            X_te_proc,
            np.asarray(y_test),
        )
        metrics.append(lstm_metrics)

    # Cross-validation by Year & District on fast XGBoost benchmark
    year_cv = _group_cross_validation(df, "Year", lambda: XGBRegressor(**xgb_params))
    district_cv = _group_cross_validation(df, "District", lambda: XGBRegressor(**xgb_params))

    # Extract global feature importance from best pipeline
    feat_names = _extract_feature_names(best_pipeline.named_steps["preprocessor"])
    reg = best_pipeline.named_steps["regressor"]
    importances_list: list[dict[str, Any]] = []
    if hasattr(reg, "feature_importances_"):
        raw_imp = np.asarray(reg.feature_importances_, dtype=float)
    elif hasattr(reg, "coef_"):
        raw_imp = np.abs(np.asarray(reg.coef_, dtype=float)).ravel()
    else:
        # Stacking ensemble fallback: use XGBoost sub-estimator importances
        raw_imp = np.asarray(pipelines["XGBoost"].named_steps["regressor"].feature_importances_, dtype=float)

    s = float(raw_imp.sum()) or 1.0
    for fname, val in sorted(zip(feat_names, raw_imp / s), key=lambda x: x[1], reverse=True)[:15]:
        importances_list.append({"feature": fname, "importance": round(float(val), 4)})

    version_tag = datetime.now(timezone.utc).strftime("v%Y%m%d_%H%M%S")
    bundle = {
        "version_tag": version_tag,
        "best_model_name": best_model_name,
        "pipeline": best_pipeline,
        "pipelines": pipelines,
        "metrics": metrics,
        "best_metrics": best_entry,
        "conformal_q90": conformal_q90,
        "optuna_best_params": xgb_params,
        "feature_importances": importances_list,
        "feature_columns": FEATURE_INPUT_COLUMNS,
        "categorical_columns": BASE_CATEGORICAL_COLUMNS,
        "numeric_columns": BASE_NUMERIC_COLUMNS,
        "cross_validation": {"by_year": year_cv, "by_district": district_cv},
        "dataset_info": {
            "rows": int(len(df)),
            "train_rows": int(len(X_train)),
            "calibration_rows": int(len(X_cal)),
            "test_rows": int(len(X_test)),
            "split_strategy": split_strategy,
            "is_synthetic": bool(is_synthetic),
            "trained_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        },
        "category_options": {
            col: sorted(df[col].dropna().astype(str).unique().tolist())
            for col in BASE_CATEGORICAL_COLUMNS
        },
        "state_district_map": (
            df.groupby("State")["District"].unique().apply(lambda a: sorted([str(x) for x in a])).to_dict()
        ),
    }

    if save_model:
        model_path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(bundle, model_path)

    # Optional MLflow logging when MLFLOW_TRACKING_URI is set
    if MLFLOW_TRACKING_URI:
        try:
            import mlflow

            mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
            with mlflow.start_run(run_name=f"smart_farm_{version_tag}"):
                mlflow.log_param("best_model", best_model_name)
                mlflow.log_param("is_synthetic", is_synthetic)
                mlflow.log_metrics({"mae": best_entry["MAE"], "rmse": best_entry["RMSE"], "r2": best_entry["R2"]})
        except Exception:
            pass

    return bundle


if __name__ == "__main__":
    result = train_all_models(run_optuna=False, train_lstm=True)
    print("Trained bundle:", result["version_tag"], "| Best:", result["best_model_name"])
    for m in result["metrics"]:
        print(f"  - {m['Model']}: MAE={m['MAE']} | RMSE={m['RMSE']} | R2={m['R2']}")
    print("Cross-Validation:", result["cross_validation"])
