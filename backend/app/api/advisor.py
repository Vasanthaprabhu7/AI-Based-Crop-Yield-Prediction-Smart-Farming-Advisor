"""Smart Farming Advisor, Crop Recommendation, What-If Simulator, Cost-Benefit, and PDF export endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from fastapi.responses import Response

from backend.app.advisor.engine import (
    build_fertilizer_guidance,
    build_irrigation_guidance,
    build_sowing_guidance,
    build_weather_risk_alerts,
    compute_cost_benefit,
    recommend_crops_and_varieties,
)
from backend.app.authentication.security import get_current_user
from backend.app.config import DEFAULT_DATASET_PATH
from backend.app.ml.dataset import load_or_create_demo_dataset
from backend.app.ml.predictor import run_prediction
from backend.app.models.db_models import User
from backend.app.reports.pdf_report import generate_advisory_pdf
from backend.app.schemas.pydantic_schemas import (
    AdvisoryFullRequest,
    CostBenefitRequest,
    CropRecommendationRequest,
    WhatIfRequest,
)

router = APIRouter(prefix="/api/v1/advisor", tags=["Smart Farming Advisor"])


@router.post("/recommend-crops")
def recommend_crops(
    payload: CropRecommendationRequest,
    current_user: User = Depends(get_current_user),
) -> dict:
    df, _, is_synthetic = load_or_create_demo_dataset(DEFAULT_DATASET_PATH)
    recs = recommend_crops_and_varieties(
        soil_type=payload.soil_type,
        soil_ph=payload.soil_ph,
        nitrogen=payload.nitrogen,
        phosphorus=payload.phosphorus,
        potassium=payload.potassium,
        rainfall_mm=payload.rainfall_mm,
        temperature_c=payload.temperature_c,
        humidity=payload.humidity,
        df=df,
        top_n=payload.top_n,
    )
    return {"is_synthetic_dataset": is_synthetic, "recommendations": recs}


@router.post("/full-advisory")
def full_advisory(
    payload: AdvisoryFullRequest,
    current_user: User = Depends(get_current_user),
) -> dict:
    df, _, _ = load_or_create_demo_dataset(DEFAULT_DATASET_PATH)
    p_in = payload.prediction_input.model_dump()
    pred = run_prediction(p_in, model_override=payload.prediction_input.model_override)

    fert = build_fertilizer_guidance(p_in["nitrogen"], p_in["phosphorus"], p_in["potassium"], p_in["soil_ph"], p_in["crop"])
    irr = build_irrigation_guidance(p_in["rainfall_mm"], p_in["temperature_c"], p_in["irrigation"], p_in["crop"])
    sow = build_sowing_guidance(p_in["crop"], p_in["sowing_month"], p_in["season"])
    alerts = build_weather_risk_alerts(
        p_in["rainfall_mm"],
        p_in["temperature_c"],
        p_in["humidity"],
        pred["normalized_inputs"]["Dry_Spell_Days"],
    )
    recs = recommend_crops_and_varieties(
        p_in["soil_type"], p_in["soil_ph"], p_in["nitrogen"], p_in["phosphorus"], p_in["potassium"],
        p_in["rainfall_mm"], p_in["temperature_c"], p_in["humidity"], df=df, top_n=4,
    )

    cost_benefit = None
    if payload.cost_config is not None:
        cc = payload.cost_config
        cost_benefit = compute_cost_benefit(
            pred["predicted_yield_t_ha"],
            p_in["area_hectares"],
            cc.crop_price_per_tonne,
            cc.fertilizer_cost_per_ha,
            cc.irrigation_cost_per_ha,
            cc.other_input_cost_per_ha,
        )

    return {
        "prediction": pred,
        "fertilizer_guidance": fert,
        "irrigation_guidance": irr,
        "sowing_guidance": sow,
        "weather_alerts": alerts,
        "crop_recommendations": recs,
        "cost_benefit": cost_benefit,
        "advisory_label": "Advisory decision-support only; verify with local agricultural extension guidelines.",
    }


@router.post("/what-if")
def what_if_simulation(
    payload: WhatIfRequest,
    current_user: User = Depends(get_current_user),
) -> dict:
    base_dict = payload.baseline.model_dump()
    base_pred = run_prediction(base_dict, model_override=payload.baseline.model_override)

    mod_dict = {
        **base_dict,
        "rainfall_mm": payload.rainfall_mm,
        "nitrogen": payload.nitrogen,
        "phosphorus": payload.phosphorus,
        "potassium": payload.potassium,
        "irrigation": payload.irrigation,
        "fertilizer_used": payload.fertilizer_used,
        "sowing_month": payload.sowing_month,
    }
    mod_pred = run_prediction(mod_dict, model_override=payload.baseline.model_override)

    diff_yield = round(mod_pred["predicted_yield_t_ha"] - base_pred["predicted_yield_t_ha"], 2)
    diff_prod = round(mod_pred["total_production_tonnes"] - base_pred["total_production_tonnes"], 2)
    pct = round((diff_yield / base_pred["predicted_yield_t_ha"] * 100.0), 1) if base_pred["predicted_yield_t_ha"] > 0 else 0.0

    return {
        "baseline": base_pred,
        "modified": mod_pred,
        "yield_difference_t_ha": diff_yield,
        "production_difference_tonnes": diff_prod,
        "percent_change": pct,
        "label": "Simulated estimate based on trained ML pipeline",
    }


@router.post("/cost-benefit")
def cost_benefit_endpoint(
    payload: CostBenefitRequest,
    current_user: User = Depends(get_current_user),
) -> dict:
    return compute_cost_benefit(
        payload.predicted_yield_t_ha,
        payload.area_hectares,
        payload.crop_price_per_tonne,
        payload.fertilizer_cost_per_ha,
        payload.irrigation_cost_per_ha,
        payload.other_input_cost_per_ha,
    )


@router.post("/report-pdf")
def export_advisory_pdf(
    payload: AdvisoryFullRequest,
    current_user: User = Depends(get_current_user),
) -> Response:
    df, _, _ = load_or_create_demo_dataset(DEFAULT_DATASET_PATH)
    p_in = payload.prediction_input.model_dump()
    pred = run_prediction(p_in, model_override=payload.prediction_input.model_override)
    fert = build_fertilizer_guidance(p_in["nitrogen"], p_in["phosphorus"], p_in["potassium"], p_in["soil_ph"], p_in["crop"])
    irr = build_irrigation_guidance(p_in["rainfall_mm"], p_in["temperature_c"], p_in["irrigation"], p_in["crop"])
    sow = build_sowing_guidance(p_in["crop"], p_in["sowing_month"], p_in["season"])
    alerts = build_weather_risk_alerts(
        p_in["rainfall_mm"],
        p_in["temperature_c"],
        p_in["humidity"],
        pred["normalized_inputs"]["Dry_Spell_Days"],
    )
    recs = recommend_crops_and_varieties(
        p_in["soil_type"], p_in["soil_ph"], p_in["nitrogen"], p_in["phosphorus"], p_in["potassium"],
        p_in["rainfall_mm"], p_in["temperature_c"], p_in["humidity"], df=df, top_n=3,
    )

    pdf_bytes = generate_advisory_pdf(
        farmer_name=current_user.full_name,
        prediction=pred,
        fertilizer=fert,
        irrigation=irr,
        sowing=sow,
        alerts=alerts,
        recommendations=recs,
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=smart_farm_advisory_{pred['crop'].lower()}.pdf"},
    )
