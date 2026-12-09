"""Leak-free feature engineering, ColumnTransformer preprocessing, and temporal splitting."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

BASE_CATEGORICAL_COLUMNS = [
    "State",
    "District",
    "Crop",
    "Crop_Variety",
    "Season",
    "Soil_Type",
    "Irrigation",
    "Fertilizer_Used",
    "Sowing_Month",
]

BASE_NUMERIC_COLUMNS = [
    "Soil_pH",
    "Nitrogen",
    "Phosphorus",
    "Potassium",
    "Organic_Carbon",
    "Rainfall_mm",
    "Temperature_C",
    "Humidity",
    "Solar_Radiation",
    "NDVI",
    "Dry_Spell_Days",
    "Area_Hectares",
    "Year",
]

ENGINEERED_NUMERIC_COLUMNS = [
    "Growing_Degree_Days",
    "Rainfall_Deficit",
    "Dry_Spell_Length",
    "Soil_Fertility_Index",
    "Seasonal_Weather_Score",
]

ALL_NUMERIC_COLUMNS = BASE_NUMERIC_COLUMNS + ENGINEERED_NUMERIC_COLUMNS
FEATURE_INPUT_COLUMNS = BASE_CATEGORICAL_COLUMNS + BASE_NUMERIC_COLUMNS


class AgriculturalFeatureEngineer(BaseEstimator, TransformerMixin):
    """Derive agronomic features (GDD, Rainfall Deficit, Dry Spell, Soil Fertility, Weather Score)."""

    def fit(self, X: pd.DataFrame, y=None):
        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        df = X.copy()
        temp = pd.to_numeric(df["Temperature_C"], errors="coerce").fillna(25.0)
        rain = pd.to_numeric(df["Rainfall_mm"], errors="coerce").fillna(750.0)
        hum = pd.to_numeric(df["Humidity"], errors="coerce").fillna(65.0)
        solar = pd.to_numeric(df.get("Solar_Radiation", 18.5), errors="coerce").fillna(18.5)
        n = pd.to_numeric(df["Nitrogen"], errors="coerce").fillna(80.0)
        p = pd.to_numeric(df["Phosphorus"], errors="coerce").fillna(40.0)
        k = pd.to_numeric(df["Potassium"], errors="coerce").fillna(40.0)
        oc = pd.to_numeric(df.get("Organic_Carbon", 0.65), errors="coerce").fillna(0.65)
        dry = pd.to_numeric(df.get("Dry_Spell_Days", 7.0), errors="coerce").fillna(7.0)

        # 1. Growing Degree Days (base temp 10 C over ~120-day season)
        df["Growing_Degree_Days"] = np.maximum(0.0, temp - 10.0) * 120.0
        # 2. Rainfall Deficit relative to 900 mm benchmark
        df["Rainfall_Deficit"] = np.maximum(0.0, 900.0 - rain)
        # 3. Dry Spell Length (days)
        df["Dry_Spell_Length"] = np.maximum(0.0, dry)
        # 4. Soil Fertility Index (normalized NPK + organic carbon composite)
        df["Soil_Fertility_Index"] = (n / 140.0 + p / 70.0 + k / 70.0 + oc / 1.0) / 4.0
        # 5. Seasonal Weather Feature
        df["Seasonal_Weather_Score"] = (solar / 20.0) * (hum / 70.0)
        return df


def build_preprocessing_pipeline() -> Pipeline:
    """Return an unfitted Pipeline performing feature engineering + ColumnTransformer."""
    numeric_pipe = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    categorical_pipe = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]
    )
    col_tf = ColumnTransformer(
        transformers=[
            ("num", numeric_pipe, ALL_NUMERIC_COLUMNS),
            ("cat", categorical_pipe, BASE_CATEGORICAL_COLUMNS),
        ],
        remainder="drop",
    )
    return Pipeline(
        steps=[
            ("feature_engineer", AgriculturalFeatureEngineer()),
            ("column_transformer", col_tf),
        ]
    )


def temporal_train_test_split(
    df: pd.DataFrame,
    test_years_cutoff: int = 2024,
    random_state: int = 42,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series, str]:
    """Use temporal split by Year when multiple years span cutoff; fall back to reproducible random split."""
    X = df[FEATURE_INPUT_COLUMNS].copy()
    y = df["Yield_Ton_Per_Hectare"].astype(float).copy()

    if "Year" in df.columns and df["Year"].nunique() >= 3:
        train_mask = df["Year"] < test_years_cutoff
        test_mask = df["Year"] >= test_years_cutoff
        if train_mask.sum() >= 30 and test_mask.sum() >= 15:
            return (
                X.loc[train_mask].reset_index(drop=True),
                X.loc[test_mask].reset_index(drop=True),
                y.loc[train_mask].reset_index(drop=True),
                y.loc[test_mask].reset_index(drop=True),
                f"temporal_split (train Year < {test_years_cutoff}, test Year >= {test_years_cutoff})",
            )

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=random_state)
    return X_train, X_test, y_train, y_test, "random_80_20_split"
