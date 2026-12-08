"""Dataset generation, validation, cleaning, and Scikit-learn preprocessing pipeline."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.config import (
    CATEGORICAL_COLUMNS,
    DEFAULT_DATASET_PATH,
    FERTILIZER_TYPES,
    IRRIGATION_TYPES,
    MONTHS,
    NUMERIC_BOUNDS,
    NUMERIC_COLUMNS,
    REQUIRED_COLUMNS,
    SAMPLE_DATASET_PATH,
    STATE_DISTRICTS,
    TARGET_COLUMN,
)

# Agronomic profile anchors used strictly to synthesize demonstration data
_CROP_SYNTH_PROFILES: dict[str, dict[str, Any]] = {
    "Rice": {
        "base_yield": 4.2,
        "opt_ph": 6.2,
        "opt_rain": 1350.0,
        "opt_temp": 27.0,
        "opt_hum": 78.0,
        "n_range": (70, 140),
        "p_range": (30, 70),
        "k_range": (30, 70),
        "seasons": ["Kharif", "Rabi"],
        "soils": ["Alluvial", "Clay", "Loamy"],
        "months": ["June", "July", "November", "December"],
    },
    "Wheat": {
        "base_yield": 3.8,
        "opt_ph": 6.8,
        "opt_rain": 550.0,
        "opt_temp": 20.0,
        "opt_hum": 58.0,
        "n_range": (80, 145),
        "p_range": (35, 75),
        "k_range": (25, 60),
        "seasons": ["Rabi"],
        "soils": ["Alluvial", "Loamy", "Clay"],
        "months": ["November", "December"],
    },
    "Maize": {
        "base_yield": 4.5,
        "opt_ph": 6.5,
        "opt_rain": 750.0,
        "opt_temp": 25.0,
        "opt_hum": 65.0,
        "n_range": (75, 140),
        "p_range": (35, 70),
        "k_range": (30, 65),
        "seasons": ["Kharif", "Rabi", "Zaid"],
        "soils": ["Loamy", "Alluvial", "Red"],
        "months": ["June", "July", "January", "February"],
    },
    "Sugarcane": {
        "base_yield": 72.0,
        "opt_ph": 6.8,
        "opt_rain": 1400.0,
        "opt_temp": 29.0,
        "opt_hum": 72.0,
        "n_range": (120, 220),
        "p_range": (50, 100),
        "k_range": (60, 130),
        "seasons": ["Whole Year"],
        "soils": ["Alluvial", "Black", "Loamy"],
        "months": ["January", "February", "March", "October"],
    },
    "Cotton": {
        "base_yield": 2.4,
        "opt_ph": 7.1,
        "opt_rain": 700.0,
        "opt_temp": 28.0,
        "opt_hum": 60.0,
        "n_range": (60, 125),
        "p_range": (30, 65),
        "k_range": (30, 70),
        "seasons": ["Kharif"],
        "soils": ["Black", "Alluvial", "Red"],
        "months": ["May", "June", "July"],
    },
    "Groundnut": {
        "base_yield": 2.3,
        "opt_ph": 6.3,
        "opt_rain": 620.0,
        "opt_temp": 27.0,
        "opt_hum": 62.0,
        "n_range": (20, 55),
        "p_range": (35, 75),
        "k_range": (30, 70),
        "seasons": ["Kharif", "Rabi", "Zaid"],
        "soils": ["Sandy", "Red", "Loamy"],
        "months": ["June", "July", "December", "January"],
    },
    "Soybean": {
        "base_yield": 2.1,
        "opt_ph": 6.4,
        "opt_rain": 720.0,
        "opt_temp": 26.0,
        "opt_hum": 66.0,
        "n_range": (25, 60),
        "p_range": (40, 80),
        "k_range": (25, 60),
        "seasons": ["Kharif"],
        "soils": ["Black", "Loamy"],
        "months": ["June", "July"],
    },
    "Millet": {
        "base_yield": 2.0,
        "opt_ph": 6.6,
        "opt_rain": 450.0,
        "opt_temp": 30.0,
        "opt_hum": 52.0,
        "n_range": (35, 80),
        "p_range": (20, 50),
        "k_range": (20, 55),
        "seasons": ["Kharif", "Rabi"],
        "soils": ["Sandy", "Red", "Loamy"],
        "months": ["June", "July", "October"],
    },
}

_IRRIGATION_FACTOR = {
    "Drip": 1.14,
    "Sprinkler": 1.09,
    "Canal": 1.04,
    "Tube Well": 1.06,
    "Rainfed": 0.86,
}

_FERTILIZER_FACTOR = {
    "NPK Balanced": 1.12,
    "DAP + Potash": 1.07,
    "Urea Rich": 1.03,
    "Organic": 1.01,
    "Minimal": 0.84,
}


def generate_synthetic_dataset(
    n_samples: int = 1500,
    random_state: int = 42,
    include_dirty_samples: bool = True,
) -> pd.DataFrame:
    """Generate a clearly synthetic demonstration dataset with realistic feature correlations."""
    rng = np.random.default_rng(random_state)
    states = list(STATE_DISTRICTS.keys())
    crops = list(_CROP_SYNTH_PROFILES.keys())
    rows: list[dict[str, Any]] = []

    for _ in range(n_samples):
        state = str(rng.choice(states))
        district = str(rng.choice(STATE_DISTRICTS[state]))
        crop = str(rng.choice(crops))
        prof = _CROP_SYNTH_PROFILES[crop]

        season = str(rng.choice(prof["seasons"]))
        # Occasionally mix soil types so model learns soil suitability effects
        if rng.random() < 0.82:
            soil_type = str(rng.choice(prof["soils"]))
            soil_bonus = 1.06
        else:
            all_soils = ["Alluvial", "Black", "Red", "Loamy", "Sandy", "Clay"]
            soil_type = str(rng.choice(all_soils))
            soil_bonus = 0.92

        irrigation = str(rng.choice(IRRIGATION_TYPES, p=[0.18, 0.17, 0.25, 0.22, 0.18]))
        fertilizer = str(rng.choice(FERTILIZER_TYPES, p=[0.30, 0.22, 0.20, 0.16, 0.12]))
        if rng.random() < 0.85:
            sowing_month = str(rng.choice(prof["months"]))
            month_bonus = 1.05
        else:
            sowing_month = str(rng.choice(MONTHS))
            month_bonus = 0.88

        soil_ph = float(np.clip(rng.normal(prof["opt_ph"], 0.65), 4.5, 8.8))
        nitrogen = float(np.clip(rng.uniform(*prof["n_range"]) + rng.normal(0, 10), 10, 260))
        phosphorus = float(np.clip(rng.uniform(*prof["p_range"]) + rng.normal(0, 6), 8, 150))
        potassium = float(np.clip(rng.uniform(*prof["k_range"]) + rng.normal(0, 8), 8, 220))

        rainfall = float(np.clip(rng.normal(prof["opt_rain"], prof["opt_rain"] * 0.26), 120, 2800))
        temperature = float(np.clip(rng.normal(prof["opt_temp"], 3.8), 11.0, 42.0))
        humidity = float(np.clip(rng.normal(prof["opt_hum"], 10.0), 25.0, 96.0))
        area = float(np.round(np.clip(rng.lognormal(mean=0.8, sigma=0.75), 0.3, 45.0), 2))

        # Compute synthetic yield using smooth domain-inspired response curves + noise
        ph_penalty = max(0.65, 1.0 - 0.11 * abs(soil_ph - prof["opt_ph"]) ** 1.4)
        rain_ratio = (rainfall - prof["opt_rain"]) / max(prof["opt_rain"], 1.0)
        rain_factor = max(0.55, 1.04 - 0.45 * (rain_ratio ** 2))
        temp_factor = max(0.60, 1.03 - 0.008 * ((temperature - prof["opt_temp"]) ** 2))
        hum_factor = max(0.75, 1.02 - 0.0004 * ((humidity - prof["opt_hum"]) ** 2))

        n_mid = sum(prof["n_range"]) / 2.0
        p_mid = sum(prof["p_range"]) / 2.0
        k_mid = sum(prof["k_range"]) / 2.0
        nutrient_score = (
            0.92
            + 0.08 * np.tanh((nitrogen - n_mid) / 40.0)
            + 0.06 * np.tanh((phosphorus - p_mid) / 25.0)
            + 0.05 * np.tanh((potassium - k_mid) / 30.0)
        )

        # Rainfed suffers more when rainfall is below optimal
        irr_mult = _IRRIGATION_FACTOR[irrigation]
        if irrigation == "Rainfed" and rainfall < prof["opt_rain"] * 0.75:
            irr_mult *= 0.80

        fert_mult = _FERTILIZER_FACTOR[fertilizer]
        noise = float(rng.normal(1.0, 0.055))

        raw_yield = (
            prof["base_yield"]
            * soil_bonus
            * month_bonus
            * ph_penalty
            * rain_factor
            * temp_factor
            * hum_factor
            * nutrient_score
            * irr_mult
            * fert_mult
            * noise
        )
        yield_val = float(np.round(np.clip(raw_yield, 0.25, 130.0), 2))

        rows.append(
            {
                "State": state,
                "District": district,
                "Crop": crop,
                "Season": season,
                "Soil_Type": soil_type,
                "Soil_pH": round(soil_ph, 2),
                "Nitrogen": round(nitrogen, 1),
                "Phosphorus": round(phosphorus, 1),
                "Potassium": round(potassium, 1),
                "Rainfall_mm": round(rainfall, 1),
                "Temperature_C": round(temperature, 1),
                "Humidity": round(humidity, 1),
                "Area_Hectares": area,
                "Irrigation": irrigation,
                "Fertilizer_Used": fertilizer,
                "Sowing_Month": sowing_month,
                "Yield_Ton_Per_Hectare": yield_val,
            }
        )

    df = pd.DataFrame(rows, columns=REQUIRED_COLUMNS)

    if include_dirty_samples and len(df) >= 50:
        # Inject a small number of missing values and duplicates so cleaning logic is exercised
        for idx, col in [(5, "Soil_pH"), (18, "Nitrogen"), (33, "Rainfall_mm"), (47, "Humidity"), (62, "Irrigation")]:
            df.loc[idx, col] = np.nan
        dup_rows = df.iloc[[2, 10, 25]].copy()
        df = pd.concat([df, dup_rows], ignore_index=True)

    return df


def save_demonstration_datasets(
    dataset_path: Path = DEFAULT_DATASET_PATH,
    sample_path: Path = SAMPLE_DATASET_PATH,
    n_samples: int = 1500,
    random_state: int = 42,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Generate and persist the main synthetic demonstration dataset and a 60-row sample CSV."""
    dataset_path.parent.mkdir(parents=True, exist_ok=True)
    df = generate_synthetic_dataset(n_samples=n_samples, random_state=random_state, include_dirty_samples=True)
    df.to_csv(dataset_path, index=False)

    sample_df = df.dropna().drop_duplicates().head(60).copy()
    sample_df.to_csv(sample_path, index=False)
    return df, sample_df


def validate_dataset_columns(df: pd.DataFrame) -> tuple[bool, list[str], str]:
    """Check whether a DataFrame contains all required schema columns."""
    if df is None or df.empty:
        return False, REQUIRED_COLUMNS.copy(), "Uploaded dataset is empty."
    df_cols = [str(c).strip() for c in df.columns]
    missing = [col for col in REQUIRED_COLUMNS if col not in df_cols]
    if missing:
        return False, missing, f"Missing required columns: {', '.join(missing)}"
    return True, [], "All required columns are present."


def clean_dataset(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Clean raw dataset: strip strings, deduplicate, impute missing values, and cap outliers."""
    working = df.copy()
    working.columns = [str(c).strip() for c in working.columns]

    initial_rows = len(working)
    working = working.drop_duplicates().reset_index(drop=True)
    duplicates_removed = initial_rows - len(working)

    # Coerce numeric columns including target
    for col in NUMERIC_COLUMNS + [TARGET_COLUMN]:
        working[col] = pd.to_numeric(working[col], errors="coerce")

    # Drop rows with missing or non-positive target yield
    before_target_drop = len(working)
    working = working.dropna(subset=[TARGET_COLUMN])
    working = working[working[TARGET_COLUMN] > 0].reset_index(drop=True)
    target_rows_dropped = before_target_drop - len(working)

    missing_filled = 0
    for col in CATEGORICAL_COLUMNS:
        working[col] = working[col].astype("string").str.strip()
        na_mask = working[col].isna() | (working[col] == "") | (working[col].str.lower() == "nan")
        if na_mask.any():
            mode_vals = working.loc[~na_mask, col].mode()
            fill_val = str(mode_vals.iloc[0]) if not mode_vals.empty else "Unknown"
            missing_filled += int(na_mask.sum())
            working.loc[na_mask, col] = fill_val
        working[col] = working[col].astype(str)

    for col in NUMERIC_COLUMNS:
        na_count = int(working[col].isna().sum())
        if na_count > 0:
            median_val = float(working[col].median()) if not working[col].dropna().empty else 0.0
            working[col] = working[col].fillna(median_val)
            missing_filled += na_count

    # Outlier handling: clip numeric features to domain bounds and IQR fences (for non-crop-scaled cols)
    outliers_capped = 0
    for col in NUMERIC_COLUMNS:
        low_bound, high_bound = NUMERIC_BOUNDS[col]
        q1 = float(working[col].quantile(0.25))
        q3 = float(working[col].quantile(0.75))
        iqr = q3 - q1
        if iqr > 0:
            iqr_low = max(low_bound, q1 - 2.0 * iqr)
            iqr_high = min(high_bound, q3 + 2.0 * iqr)
        else:
            iqr_low, iqr_high = low_bound, high_bound

        below = working[col] < iqr_low
        above = working[col] > iqr_high
        outliers_capped += int((below | above).sum())
        working[col] = working[col].clip(lower=iqr_low, upper=iqr_high)

    # Cap target only to physical domain bounds (crops like Sugarcane naturally have higher tonnage)
    t_low, t_high = NUMERIC_BOUNDS[TARGET_COLUMN]
    target_outliers = int(((working[TARGET_COLUMN] < t_low) | (working[TARGET_COLUMN] > t_high)).sum())
    outliers_capped += target_outliers
    working[TARGET_COLUMN] = working[TARGET_COLUMN].clip(lower=t_low, upper=t_high)

    report = {
        "initial_rows": initial_rows,
        "final_rows": len(working),
        "duplicates_removed": duplicates_removed,
        "target_rows_dropped": target_rows_dropped,
        "missing_values_imputed": missing_filled,
        "outliers_capped": outliers_capped,
    }
    return working[REQUIRED_COLUMNS].copy(), report


def build_preprocessor() -> ColumnTransformer:
    """Create a Scikit-learn ColumnTransformer for numeric scaling and categorical encoding."""
    numeric_transformer = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    categorical_transformer = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]
    )
    return ColumnTransformer(
        transformers=[
            ("num", numeric_transformer, NUMERIC_COLUMNS),
            ("cat", categorical_transformer, CATEGORICAL_COLUMNS),
        ],
        remainder="drop",
    )


def prepare_train_test_split(
    df: pd.DataFrame,
    test_size: float = 0.2,
    random_state: int = 42,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
    """Split cleaned DataFrame into reproducible train and test sets without target leakage."""
    feature_cols = CATEGORICAL_COLUMNS + NUMERIC_COLUMNS
    X = df[feature_cols].copy()
    y = df[TARGET_COLUMN].astype(float).copy()

    # Stratify by Crop when every crop class has at least 2 observations
    crop_counts = df["Crop"].value_counts()
    stratify = df["Crop"] if (len(crop_counts) > 1 and (crop_counts >= 2).all() and len(df) * test_size >= len(crop_counts)) else None

    return train_test_split(X, y, test_size=test_size, random_state=random_state, stratify=stratify)


def load_or_create_dataset(dataset_path: Path = DEFAULT_DATASET_PATH) -> tuple[pd.DataFrame, dict[str, Any], bool]:
    """Load dataset from CSV (creating synthetic demo dataset if absent) and clean it."""
    is_synthetic = False
    if not dataset_path.exists():
        save_demonstration_datasets(dataset_path=dataset_path)
        is_synthetic = True
    else:
        # Treat bundled default synthetic file as synthetic unless replaced by user upload
        is_synthetic = dataset_path.resolve() == DEFAULT_DATASET_PATH.resolve()

    raw_df = pd.read_csv(dataset_path)
    valid, _, msg = validate_dataset_columns(raw_df)
    if not valid:
        raise ValueError(msg)
    cleaned_df, report = clean_dataset(raw_df)
    return cleaned_df, report, is_synthetic
