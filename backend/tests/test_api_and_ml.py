"""Comprehensive pytest suite for FastAPI Auth, RBAC, Farms, ML, SHAP, Advisor, What-If, Cost-Benefit, and PDF."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from backend.app.main import app


@pytest.fixture(scope="module")
def client() -> TestClient:
    with TestClient(app) as tc:
        yield tc


def _auth_header(client: TestClient, email: str, password: str) -> dict[str, str]:
    res = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200, res.text
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_health_and_prometheus_metrics(client: TestClient) -> None:
    r1 = client.get("/health")
    assert r1.status_code == 200
    assert r1.json()["status"] == "ok"

    r2 = client.get("/metrics")
    assert r2.status_code == 200
    assert "smartfarm_http_requests_total" in r2.text


def test_registration_verification_refresh_and_rbac(client: TestClient) -> None:
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Test Farmer",
            "email": "testfarmer99@smartfarm.ai",
            "phone": "+91-9999900099",
            "password": "StrongPassword123",
            "role": "farmer",
            "preferred_language": "hi",
            "consent_given": True,
        },
    )
    assert reg.status_code == 201, reg.text
    data = reg.json()
    headers = {"Authorization": f"Bearer {data['access_token']}"}
    code = data["dev_email_verification_code"]

    verify = client.post("/api/v1/auth/verify", json={"channel": "email", "code": code}, headers=headers)
    assert verify.status_code == 200
    assert verify.json()["status"] == "verified"

    ref = client.post("/api/v1/auth/refresh", json={"refresh_token": data["refresh_token"]})
    assert ref.status_code == 200
    assert "access_token" in ref.json()

    # Farmer must be blocked from Admin and Officer endpoints
    assert client.get("/api/v1/admin/overview", headers=headers).status_code == 403
    assert client.get("/api/v1/predictions/officer-analytics", headers=headers).status_code == 403

    # Clean up synthetic test user via GDPR delete endpoint
    assert client.delete("/api/v1/auth/me", headers=headers).status_code == 200


def test_farm_and_field_ownership_isolation(client: TestClient) -> None:
    farmer_hdrs = _auth_header(client, "farmer@smartfarm.ai", "Farmer@123")
    officer_hdrs = _auth_header(client, "officer@smartfarm.ai", "Officer@123")

    farm_res = client.post(
        "/api/v1/farms/",
        json={"farm_name": "Test Orchard", "state": "Tamil Nadu", "district": "Coimbatore", "latitude": 11.01, "longitude": 76.95},
        headers=farmer_hdrs,
    )
    assert farm_res.status_code == 201
    farm_id = farm_res.json()["id"]

    # Another non-admin user cannot add a field to farmer's farm
    unauth_field = client.post(
        f"/api/v1/farms/{farm_id}/fields",
        json={
            "field_name": "Unauthorized Plot",
            "location_label": "Block X",
            "district": "Coimbatore",
            "state": "Tamil Nadu",
            "land_area_hectares": 1.5,
            "soil_type": "Loamy",
            "soil_ph": 6.5,
            "irrigation_type": "Drip",
        },
        headers=officer_hdrs,
    )
    assert unauth_field.status_code == 403

    field_res = client.post(
        f"/api/v1/farms/{farm_id}/fields",
        json={
            "field_name": "North Plot",
            "location_label": "Pollachi Road",
            "district": "Coimbatore",
            "state": "Tamil Nadu",
            "land_area_hectares": 2.0,
            "soil_type": "Loamy",
            "soil_ph": 6.6,
            "irrigation_type": "Drip",
            "crop_history": "Maize 2025",
        },
        headers=farmer_hdrs,
    )
    assert field_res.status_code == 201
    field_id = field_res.json()["id"]

    assert client.delete(f"/api/v1/farms/fields/{field_id}", headers=farmer_hdrs).status_code == 200


def test_ml_prediction_shap_interval_and_extreme_unseen_inputs(client: TestClient) -> None:
    farmer_hdrs = _auth_header(client, "farmer@smartfarm.ai", "Farmer@123")
    meta = client.get("/api/v1/predictions/metadata", headers=farmer_hdrs)
    assert meta.status_code == 200
    models = {m["Model"] for m in meta.json()["metrics"]}
    assert {"Linear Regression", "Ridge Regression", "Random Forest", "XGBoost", "LightGBM", "CatBoost", "Stacking Ensemble", "PyTorch LSTM (Weather Sequence)"}.issubset(models)

    pred_res = client.post(
        "/api/v1/predictions/yield",
        json={
            "state": "UnseenState",
            "district": "UnseenDistrict",
            "crop": "Rice",
            "crop_variety": "IR-64",
            "season": "Kharif",
            "soil_type": "Alluvial",
            "soil_ph": 4.2,
            "nitrogen": 25.0,
            "phosphorus": 15.0,
            "potassium": 20.0,
            "rainfall_mm": 2600.0,
            "temperature_c": 41.0,
            "humidity": 92.0,
            "area_hectares": 3.5,
            "irrigation": "Rainfed",
            "fertilizer_used": "Minimal",
            "sowing_month": "June",
        },
        headers=farmer_hdrs,
    )
    assert pred_res.status_code == 200, pred_res.text
    body = pred_res.json()
    assert body["predicted_yield_t_ha"] > 0
    assert body["total_production_tonnes"] == pytest.approx(round(body["predicted_yield_t_ha"] * 3.5, 2), rel=1e-2)
    pi = body["prediction_interval_90"]
    assert pi["low_t_ha"] <= body["predicted_yield_t_ha"] <= pi["high_t_ha"]
    assert len(body["shap_drivers"]) >= 1

    # Invalid pH must return 422 validation error
    bad = client.post(
        "/api/v1/predictions/yield",
        json={
            "state": "Tamil Nadu",
            "district": "Thanjavur",
            "crop": "Rice",
            "season": "Kharif",
            "soil_type": "Alluvial",
            "soil_ph": 14.0,
            "nitrogen": 80,
            "phosphorus": 40,
            "potassium": 40,
            "rainfall_mm": 1100,
            "temperature_c": 27,
            "humidity": 75,
            "area_hectares": 2.0,
            "irrigation": "Canal",
            "fertilizer_used": "NPK Balanced",
            "sowing_month": "June",
        },
        headers=farmer_hdrs,
    )
    assert bad.status_code == 422


def test_advisor_what_if_cost_benefit_and_pdf(client: TestClient) -> None:
    farmer_hdrs = _auth_header(client, "farmer@smartfarm.ai", "Farmer@123")
    base_input = {
        "state": "Tamil Nadu",
        "district": "Thanjavur",
        "crop": "Rice",
        "season": "Kharif",
        "soil_type": "Alluvial",
        "soil_ph": 6.4,
        "nitrogen": 60,
        "phosphorus": 30,
        "potassium": 30,
        "rainfall_mm": 750,
        "temperature_c": 28,
        "humidity": 74,
        "area_hectares": 2.0,
        "irrigation": "Rainfed",
        "fertilizer_used": "Minimal",
        "sowing_month": "June",
    }

    adv = client.post("/api/v1/advisor/full-advisory", json={"prediction_input": base_input}, headers=farmer_hdrs)
    assert adv.status_code == 200
    assert len(adv.json()["crop_recommendations"]) >= 1

    wif = client.post(
        "/api/v1/advisor/what-if",
        json={
            "baseline": base_input,
            "rainfall_mm": 1350,
            "nitrogen": 110,
            "phosphorus": 50,
            "potassium": 50,
            "irrigation": "Drip",
            "fertilizer_used": "NPK Balanced",
            "sowing_month": "June",
        },
        headers=farmer_hdrs,
    )
    assert wif.status_code == 200
    assert "yield_difference_t_ha" in wif.json()

    cb = client.post(
        "/api/v1/advisor/cost-benefit",
        json={
            "crop": "Rice",
            "predicted_yield_t_ha": 4.2,
            "area_hectares": 2.0,
            "crop_price_per_tonne": 22000,
            "fertilizer_cost_per_ha": 6000,
            "irrigation_cost_per_ha": 4000,
            "other_input_cost_per_ha": 10000,
        },
        headers=farmer_hdrs,
    )
    assert cb.status_code == 200
    assert cb.json()["gross_revenue"] == pytest.approx(4.2 * 2.0 * 22000, rel=1e-2)

    pdf = client.post("/api/v1/advisor/report-pdf", json={"prediction_input": base_input}, headers=farmer_hdrs)
    assert pdf.status_code == 200
    assert pdf.content.startswith(b"%PDF-")


def test_officer_and_admin_endpoints_and_csv_upload(client: TestClient) -> None:
    officer_hdrs = _auth_header(client, "officer@smartfarm.ai", "Officer@123")
    admin_hdrs = _auth_header(client, "admin@smartfarm.ai", "Admin@123")

    off = client.get("/api/v1/predictions/officer-analytics", headers=officer_hdrs)
    assert off.status_code == 200
    assert len(off.json()["district_map_points"]) >= 1

    ov = client.get("/api/v1/admin/overview", headers=admin_hdrs)
    assert ov.status_code == 200
    assert ov.json()["counts"]["total_users"] >= 3

    integ = client.get("/api/v1/integrations/status", headers=admin_hdrs)
    assert integ.status_code == 200
    assert "openweathermap" in integ.json()

    # Invalid CSV upload must return 400
    bad_csv = BytesIO(b"col_a,col_b\n1,2\n")
    bad_up = client.post(
        "/api/v1/admin/upload-dataset?retrain=false",
        files={"file": ("bad.csv", bad_csv, "text/csv")},
        headers=admin_hdrs,
    )
    assert bad_up.status_code == 400

    # Valid sample CSV upload (no retrain to keep test quick)
    sample_path = Path("backend/datasets/sample_upload.csv")
    assert sample_path.exists()
    good_up = client.post(
        "/api/v1/admin/upload-dataset?retrain=false",
        files={"file": ("sample_upload.csv", sample_path.read_bytes(), "text/csv")},
        headers=admin_hdrs,
    )
    assert good_up.status_code == 200
    assert good_up.json()["cleaning_report"]["final_rows"] == 60
