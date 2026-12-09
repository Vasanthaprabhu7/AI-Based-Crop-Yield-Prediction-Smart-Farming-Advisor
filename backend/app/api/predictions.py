"""Yield prediction, prediction history, and Agricultural Officer geospatial analytics endpoints."""

from __future__ import annotations

import json

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.authentication.security import get_current_user, require_roles
from backend.app.config import DEFAULT_DATASET_PATH
from backend.app.database.session import get_db
from backend.app.ml.dataset import STATE_DISTRICTS_COORDS, load_or_create_demo_dataset
from backend.app.ml.predictor import get_model_bundle, run_prediction
from backend.app.models.db_models import Field, PredictionRecord, User
from backend.app.schemas.pydantic_schemas import YieldPredictionRequest

router = APIRouter(prefix="/api/v1/predictions", tags=["Yield Prediction & Analytics"])


@router.get("/metadata")
def get_ml_metadata(current_user: User = Depends(get_current_user)) -> dict:
    bundle = get_model_bundle()
    merged_map: dict[str, list[str]] = {}
    for st_name, dist_dict in STATE_DISTRICTS_COORDS.items():
        merged_map[st_name] = sorted(dist_dict.keys())
    for st_name, dist_list in bundle.get("state_district_map", {}).items():
        merged_map[st_name] = sorted(set(merged_map.get(st_name, [])) | set(dist_list))

    return {
        "version_tag": bundle.get("version_tag"),
        "best_model_name": bundle.get("best_model_name"),
        "metrics": bundle.get("metrics", []),
        "cross_validation": bundle.get("cross_validation", {}),
        "feature_importances": bundle.get("feature_importances", []),
        "dataset_info": bundle.get("dataset_info", {}),
        "category_options": bundle.get("category_options", {}),
        "state_district_map": dict(sorted(merged_map.items())),
        "available_models": list(bundle.get("pipelines", {}).keys()),
    }


@router.post("/yield")
def predict_yield(
    payload: YieldPredictionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    if payload.field_id is not None:
        field = db.query(Field).filter(Field.id == payload.field_id).first()
        if not field:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Referenced field not found.")
        if field.farm.owner_id != current_user.id and current_user.role == "farmer":
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot predict on another farmer's field.")

    result = run_prediction(payload.model_dump(), model_override=payload.model_override)
    pi = result["prediction_interval_90"]

    rec = PredictionRecord(
        user_id=current_user.id,
        field_id=payload.field_id,
        state=result["state"],
        district=result["district"],
        crop=result["crop"],
        crop_variety=result["crop_variety"],
        season=payload.season,
        area_hectares=result["area_hectares"],
        predicted_yield_t_ha=result["predicted_yield_t_ha"],
        interval_low_t_ha=pi["low_t_ha"],
        interval_high_t_ha=pi["high_t_ha"],
        total_production_tonnes=result["total_production_tonnes"],
        model_used=result["model_used"],
        input_payload_json=json.dumps(result["normalized_inputs"]),
        shap_summary_json=json.dumps(result["shap_drivers"]),
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)

    return {**result, "record_id": rec.id}


@router.get("/history")
def prediction_history(
    limit: int = 25,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict]:
    query = db.query(PredictionRecord)
    if current_user.role == "farmer":
        query = query.filter(PredictionRecord.user_id == current_user.id)
    rows = query.order_by(PredictionRecord.id.desc()).limit(min(limit, 200)).all()
    return [
        {
            "id": r.id,
            "user_id": r.user_id,
            "state": r.state,
            "district": r.district,
            "crop": r.crop,
            "crop_variety": r.crop_variety,
            "season": r.season,
            "area_hectares": r.area_hectares,
            "predicted_yield_t_ha": r.predicted_yield_t_ha,
            "interval_low_t_ha": r.interval_low_t_ha,
            "interval_high_t_ha": r.interval_high_t_ha,
            "total_production_tonnes": r.total_production_tonnes,
            "model_used": r.model_used,
            "shap_drivers": json.loads(r.shap_summary_json or "[]"),
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]


@router.get("/officer-analytics")
def officer_district_analytics(
    state: str | None = None,
    crop: str | None = None,
    season: str | None = None,
    current_user: User = Depends(require_roles("officer", "admin")),
    db: Session = Depends(get_db),
) -> dict:
    """District-level yield analytics and Leaflet coordinate summaries for Agricultural Officers."""
    df, _, is_synthetic = load_or_create_demo_dataset(DEFAULT_DATASET_PATH)
    filtered = df.copy()
    if state:
        filtered = filtered[filtered["State"] == state]
    if crop:
        filtered = filtered[filtered["Crop"] == crop]
    if season:
        filtered = filtered[filtered["Season"] == season]

    district_rows = []
    for (st_name, dist_name), grp in filtered.groupby(["State", "District"]):
        coords = STATE_DISTRICTS_COORDS.get(str(st_name), {}).get(str(dist_name), (20.5937, 78.9629))
        district_rows.append(
            {
                "state": str(st_name),
                "district": str(dist_name),
                "latitude": coords[0],
                "longitude": coords[1],
                "records": int(len(grp)),
                "avg_yield_t_ha": round(float(grp["Yield_Ton_Per_Hectare"].mean()), 2),
                "avg_rainfall_mm": round(float(grp["Rainfall_mm"].mean()), 1),
                "total_estimated_tonnes": round(float((grp["Yield_Ton_Per_Hectare"] * grp["Area_Hectares"]).sum()), 1),
                "top_crop": str(grp["Crop"].mode().iloc[0]),
            }
        )

    crop_summary = [
        {
            "crop": str(c),
            "avg_yield_t_ha": round(float(g["Yield_Ton_Per_Hectare"].mean()), 2),
            "records": int(len(g)),
        }
        for c, g in filtered.groupby("Crop")
    ]
    seasonal_summary = [
        {
            "season": str(s),
            "avg_yield_t_ha": round(float(g["Yield_Ton_Per_Hectare"].mean()), 2),
            "records": int(len(g)),
        }
        for s, g in filtered.groupby("Season")
    ]
    yearly_trend = [
        {
            "year": int(yr),
            "avg_yield_t_ha": round(float(g["Yield_Ton_Per_Hectare"].mean()), 2),
            "records": int(len(g)),
        }
        for yr, g in filtered.groupby("Year")
    ]

    total_farmers = db.query(User).filter(User.role == "farmer").count()
    total_predictions = db.query(PredictionRecord).count()

    return {
        "is_synthetic_dataset": is_synthetic,
        "total_dataset_rows": int(len(filtered)),
        "registered_farmers": total_farmers,
        "total_predictions_logged": total_predictions,
        "district_map_points": district_rows,
        "crop_summary": crop_summary,
        "seasonal_summary": seasonal_summary,
        "yearly_trend": yearly_trend,
    }
