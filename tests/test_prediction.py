"""Automated pytest suite covering data, ML training, prediction, advisory, charts, PDF, and app integrity."""

from __future__ import annotations

import py_compile
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import pytest

from src.config import (
    DEFAULT_DATASET_PATH,
    DEFAULT_MODEL_PATH,
    REQUIRED_COLUMNS,
    SAMPLE_DATASET_PATH,
    TRANSLATIONS,
)
from src.data_preprocessing import (
    clean_dataset,
    generate_synthetic_dataset,
    load_or_create_dataset,
    prepare_train_test_split,
    validate_dataset_columns,
)
from src.prediction import (
    load_model_bundle,
    load_prediction_history,
    predict_crop_yield,
    save_prediction_to_db,
    validate_prediction_inputs,
)
from src.recommendations import (
    analyze_fertilizer_and_soil,
    analyze_irrigation,
    analyze_sowing_window,
    analyze_weather_risks,
    recommend_crops,
)
from src.report_generator import (
    generate_complete_project_pdf,
    generate_farming_report_pdf,
)
from src.train_model import train_and_evaluate_models, validate_dataset_for_training
from src.visualization import (
    plot_correlation_heatmap,
    plot_crop_average_yield,
    plot_crop_distribution,
    plot_crop_production_comparison,
    plot_district_yield_analysis,
    plot_feature_importance,
    plot_model_comparison,
    plot_nutrient_distribution,
    plot_rainfall_vs_yield,
    plot_soil_ph_distribution,
    plot_soil_type_analysis,
    plot_temperature_vs_yield,
    plot_what_if_comparison,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def demo_dataset() -> pd.DataFrame:
    df, _, _ = load_or_create_dataset(DEFAULT_DATASET_PATH)
    return df


@pytest.fixture(scope="module")
def trained_bundle() -> dict:
    return load_model_bundle(DEFAULT_MODEL_PATH)


def test_dataset_loads_and_has_required_columns(demo_dataset: pd.DataFrame) -> None:
    assert not demo_dataset.empty
    assert list(demo_dataset.columns) == REQUIRED_COLUMNS
    assert demo_dataset.isna().sum().sum() == 0


def test_csv_upload_validation_and_sample_retrain(tmp_path: Path) -> None:
    assert SAMPLE_DATASET_PATH.exists()
    sample_df = pd.read_csv(SAMPLE_DATASET_PATH)
    valid, missing, _ = validate_dataset_columns(sample_df)
    assert valid is True
    assert missing == []

    cleaned, _ = clean_dataset(sample_df)
    ok, _ = validate_dataset_for_training(cleaned)
    assert ok is True
    retrained = train_and_evaluate_models(
        cleaned,
        model_path=tmp_path / "sample_model.pkl",
        is_synthetic=False,
        save_model=True,
    )
    assert (tmp_path / "sample_model.pkl").exists()
    assert len(retrained["metrics"]) == 4

    bad_df = sample_df.drop(columns=["Rainfall_mm", "Yield_Ton_Per_Hectare"])
    valid_bad, missing_bad, _ = validate_dataset_columns(bad_df)
    assert valid_bad is False
    assert set(missing_bad) == {"Rainfall_mm", "Yield_Ton_Per_Hectare"}

    empty_valid, _, _ = validate_dataset_columns(pd.DataFrame())
    assert empty_valid is False


def test_preprocessing_and_split_prevent_leakage() -> None:
    raw = generate_synthetic_dataset(n_samples=120, include_dirty_samples=True)
    assert raw.isna().sum().sum() > 0
    assert raw.duplicated().sum() > 0

    cleaned, report = clean_dataset(raw)
    assert report["duplicates_removed"] >= 1
    assert report["missing_values_imputed"] >= 1
    assert cleaned.isna().sum().sum() == 0
    assert cleaned.duplicated().sum() == 0

    X_train, X_test, y_train, y_test = prepare_train_test_split(cleaned, test_size=0.2, random_state=42)
    assert len(X_train) + len(X_test) == len(cleaned)
    assert "Yield_Ton_Per_Hectare" not in X_train.columns
    assert len(y_train) == len(X_train)
    assert len(y_test) == len(X_test)


def test_model_training_and_validation(tmp_path: Path) -> None:
    small_df = generate_synthetic_dataset(n_samples=15, include_dirty_samples=False)
    ok, _ = validate_dataset_for_training(small_df)
    assert ok is False

    df = generate_synthetic_dataset(n_samples=180, include_dirty_samples=False)
    model_file = tmp_path / "test_model.pkl"
    bundle = train_and_evaluate_models(df, model_path=model_file, is_synthetic=True, save_model=True)

    assert model_file.exists()
    assert len(bundle["metrics"]) == 4
    assert bundle["best_model_name"] in {
        "Ridge Regression",
        "Random Forest Regressor",
        "Gradient Boosting Regressor",
        "XGBoost Regressor",
    }
    assert len(bundle["feature_importances"]) >= 1
    for m in bundle["metrics"]:
        assert m["MAE"] >= 0
        assert m["RMSE"] >= 0
        assert m["R2"] > 0.3

    reloaded = load_model_bundle(model_file)
    assert reloaded["best_model_name"] == bundle["best_model_name"]


def test_prediction_input_validation_and_sqlite_history(trained_bundle: dict, tmp_path: Path) -> None:
    valid_input = {
        "State": "Tamil Nadu",
        "District": "Thanjavur",
        "Crop": "Rice",
        "Season": "Kharif",
        "Soil_Type": "Alluvial",
        "Soil_pH": 6.4,
        "Nitrogen": 95.0,
        "Phosphorus": 45.0,
        "Potassium": 45.0,
        "Rainfall_mm": 1300.0,
        "Temperature_C": 27.0,
        "Humidity": 78.0,
        "Area_Hectares": 3.0,
        "Irrigation": "Canal",
        "Fertilizer_Used": "NPK Balanced",
        "Sowing_Month": "June",
    }
    res = predict_crop_yield(valid_input, bundle=trained_bundle)
    assert isinstance(res["predicted_yield_t_ha"], float)
    assert res["predicted_yield_t_ha"] > 0
    assert res["total_production_tonnes"] == pytest.approx(round(res["predicted_yield_t_ha"] * 3.0, 2), rel=1e-3)

    db_file = tmp_path / "test_history.db"
    save_prediction_to_db(res, db_path=db_file)
    hist = load_prediction_history(limit=5, db_path=db_file)
    assert len(hist) == 1
    assert hist.iloc[0]["crop"] == "Rice"

    bad_input = {**valid_input, "Soil_pH": 15.0, "District": ""}
    is_valid, errors, _ = validate_prediction_inputs(bad_input)
    assert is_valid is False
    assert len(errors) >= 2
    with pytest.raises(ValueError):
        predict_crop_yield(bad_input, bundle=trained_bundle)


def test_crop_recommendation_farming_advisor_and_whatif(
    demo_dataset: pd.DataFrame, trained_bundle: dict
) -> None:
    recs = recommend_crops(
        soil_type="Alluvial",
        soil_ph=6.3,
        nitrogen=100.0,
        phosphorus=45.0,
        potassium=45.0,
        rainfall_mm=1350.0,
        temperature_c=27.0,
        humidity=78.0,
        df=demo_dataset,
        top_n=3,
    )
    assert len(recs) == 3
    assert recs[0]["suitability_score"] >= recs[1]["suitability_score"]
    assert "reason" in recs[0] and recs[0]["reason"]

    fert = analyze_fertilizer_and_soil(20.0, 15.0, 15.0, 5.0, "Rice")
    assert set(fert["low_nutrients"]) == {"Nitrogen", "Phosphorus", "Potassium"}
    assert fert["statuses"]["Soil_pH"] == "Acidic"

    irr = analyze_irrigation(300.0, "Rainfed", "Rice")
    assert irr["status"] == "Moisture Deficit Risk"
    assert len(irr["suggestions"]) >= 1

    sow = analyze_sowing_window("Wheat", "November", "Rabi")
    assert sow["status"] == "Optimal Sowing Window"

    alerts = analyze_weather_risks(250.0, 39.0, 88.0, "Rice")
    assert len(alerts) >= 3

    base_input = {
        "State": "Tamil Nadu",
        "District": "Thanjavur",
        "Crop": "Rice",
        "Season": "Kharif",
        "Soil_Type": "Alluvial",
        "Soil_pH": 6.4,
        "Nitrogen": 40.0,
        "Phosphorus": 25.0,
        "Potassium": 25.0,
        "Rainfall_mm": 600.0,
        "Temperature_C": 27.0,
        "Humidity": 78.0,
        "Area_Hectares": 2.0,
        "Irrigation": "Rainfed",
        "Fertilizer_Used": "Minimal",
        "Sowing_Month": "June",
    }
    improved_input = {
        **base_input,
        "Nitrogen": 110.0,
        "Rainfall_mm": 1350.0,
        "Irrigation": "Drip",
        "Fertilizer_Used": "NPK Balanced",
    }
    base_pred = predict_crop_yield(base_input, bundle=trained_bundle)
    sim_pred = predict_crop_yield(improved_input, bundle=trained_bundle)
    assert sim_pred["predicted_yield_t_ha"] > base_pred["predicted_yield_t_ha"]


def test_visualizations_and_pdf_generation(demo_dataset: pd.DataFrame, trained_bundle: dict) -> None:
    figs = [
        plot_crop_average_yield(demo_dataset),
        plot_rainfall_vs_yield(demo_dataset),
        plot_temperature_vs_yield(demo_dataset),
        plot_soil_ph_distribution(demo_dataset),
        plot_nutrient_distribution(demo_dataset),
        plot_crop_production_comparison(demo_dataset),
        plot_correlation_heatmap(demo_dataset),
        plot_district_yield_analysis(demo_dataset),
        plot_soil_type_analysis(demo_dataset),
        plot_crop_distribution(demo_dataset),
        plot_model_comparison(trained_bundle["metrics"]),
        plot_feature_importance(trained_bundle["feature_importances"]),
        plot_what_if_comparison(4.2, 4.8, 2.5),
    ]
    for fig in figs:
        assert isinstance(fig, go.Figure)
        assert len(fig.data) >= 1

    sample_input = {
        "State": "Tamil Nadu",
        "District": "Coimbatore",
        "Crop": "Maize",
        "Season": "Kharif",
        "Soil_Type": "Loamy",
        "Soil_pH": 6.5,
        "Nitrogen": 90.0,
        "Phosphorus": 45.0,
        "Potassium": 45.0,
        "Rainfall_mm": 750.0,
        "Temperature_C": 25.0,
        "Humidity": 65.0,
        "Area_Hectares": 2.0,
        "Irrigation": "Drip",
        "Fertilizer_Used": "NPK Balanced",
        "Sowing_Month": "June",
    }
    pred = predict_crop_yield(sample_input, bundle=trained_bundle)
    fert = analyze_fertilizer_and_soil(90.0, 45.0, 45.0, 6.5, "Maize")
    irr = analyze_irrigation(750.0, "Drip", "Maize")
    sow = analyze_sowing_window("Maize", "June", "Kharif")
    alerts = analyze_weather_risks(750.0, 25.0, 65.0, "Maize")
    recs = recommend_crops("Loamy", 6.5, 90.0, 45.0, 45.0, 750.0, 25.0, 65.0, df=demo_dataset)

    pdf_bytes = generate_farming_report_pdf(pred, fert, irr, sow, alerts, recs)
    assert isinstance(pdf_bytes, bytes)
    assert len(pdf_bytes) > 1000
    assert pdf_bytes.startswith(b"%PDF-")

    project_pdf = generate_complete_project_pdf(trained_bundle, demo_dataset, output_path=None)
    assert isinstance(project_pdf, bytes)
    assert len(project_pdf) > 5000
    assert project_pdf.startswith(b"%PDF-")


def test_translations_and_ui_modules_compile_cleanly() -> None:
    assert set(TRANSLATIONS["en"].keys()) == set(TRANSLATIONS["ta"].keys())
    for script in [
        "app.py",
        "pages/1_Crop_Prediction.py",
        "pages/2_Crop_Recommendation.py",
        "pages/3_Smart_Farming_Advisor.py",
        "pages/4_Analytics_Dashboard.py",
        "pages/5_About_Project.py",
    ]:
        script_path = PROJECT_ROOT / script
        assert script_path.exists(), f"Missing script {script}"
        py_compile.compile(str(script_path), doraise=True)
