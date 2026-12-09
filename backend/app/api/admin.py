"""Admin Control Panel APIs: user stats, CSV dataset upload, model retraining, version management."""

from __future__ import annotations

import json
from io import BytesIO

import pandas as pd
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from backend.app.authentication.security import require_roles
from backend.app.config import DATASETS_DIR, DEFAULT_MODEL_BUNDLE_PATH
from backend.app.database.session import get_db
from backend.app.ml.dataset import validate_and_normalize_dataframe
from backend.app.ml.predictor import get_model_bundle
from backend.app.ml.train_pipeline import train_all_models
from backend.app.models.db_models import AuditLog, DatasetUpload, ModelVersion, PredictionRecord, User
from backend.app.schemas.pydantic_schemas import TrainingTriggerRequest

router = APIRouter(prefix="/api/v1/admin", tags=["Admin Control Panel"])


@router.get("/overview")
def admin_overview(
    current_admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
) -> dict:
    bundle = get_model_bundle()
    versions = db.query(ModelVersion).order_by(ModelVersion.id.desc()).limit(15).all()
    uploads = db.query(DatasetUpload).order_by(DatasetUpload.id.desc()).limit(10).all()
    logs = db.query(AuditLog).order_by(AuditLog.id.desc()).limit(20).all()

    return {
        "counts": {
            "total_users": db.query(User).count(),
            "farmers": db.query(User).filter(User.role == "farmer").count(),
            "officers": db.query(User).filter(User.role == "officer").count(),
            "admins": db.query(User).filter(User.role == "admin").count(),
            "total_predictions": db.query(PredictionRecord).count(),
        },
        "active_model": {
            "version_tag": bundle.get("version_tag"),
            "best_model_name": bundle.get("best_model_name"),
            "best_metrics": bundle.get("best_metrics", {}),
            "metrics": bundle.get("metrics", []),
            "cross_validation": bundle.get("cross_validation", {}),
            "dataset_info": bundle.get("dataset_info", {}),
        },
        "model_versions": [
            {
                "version_tag": v.version_tag,
                "best_model_name": v.best_model_name,
                "mae": v.mae,
                "rmse": v.rmse,
                "r2": v.r2,
                "is_synthetic": v.is_synthetic,
                "dataset_rows": v.dataset_rows,
                "is_active": v.is_active,
                "created_at": v.created_at.isoformat(),
            }
            for v in versions
        ],
        "dataset_uploads": [
            {
                "id": u.id,
                "filename": u.filename,
                "rows_initial": u.rows_initial,
                "rows_clean": u.rows_clean,
                "is_synthetic": u.is_synthetic,
                "created_at": u.created_at.isoformat(),
            }
            for u in uploads
        ],
        "recent_activity": [
            {"id": l.id, "user_id": l.user_id, "action": l.action, "detail": l.detail, "created_at": l.created_at.isoformat()}
            for l in logs
        ],
    }


@router.post("/upload-dataset")
async def upload_training_dataset(
    file: UploadFile = File(...),
    retrain: bool = True,
    current_admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
) -> dict:
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only .csv files are supported.")

    raw_bytes = await file.read()
    try:
        raw_df = pd.read_csv(BytesIO(raw_bytes))
        cleaned_df, report = validate_and_normalize_dataframe(raw_df)
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"CSV validation error: {exc}") from exc

    save_path = DATASETS_DIR / f"uploaded_{file.filename}"
    save_path.parent.mkdir(parents=True, exist_ok=True)
    cleaned_df.to_csv(save_path, index=False)

    upload_rec = DatasetUpload(
        uploaded_by_id=current_admin.id,
        filename=file.filename,
        rows_initial=report["initial_rows"],
        rows_clean=report["final_rows"],
        is_synthetic=False,
    )
    db.add(upload_rec)
    db.add(AuditLog(user_id=current_admin.id, action="DATASET_UPLOADED", detail=f"{file.filename} ({report['final_rows']} clean rows)"))
    db.commit()

    retrain_summary = None
    if retrain:
        if len(cleaned_df) < 35:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded dataset needs at least 35 valid rows to retrain.")
        bundle = train_all_models(df=cleaned_df, is_synthetic=False, run_optuna=False, train_lstm=True, model_path=DEFAULT_MODEL_BUNDLE_PATH)
        get_model_bundle(force_reload=True)
        _record_model_version(db, bundle)
        retrain_summary = {"version_tag": bundle["version_tag"], "best_model_name": bundle["best_model_name"], "best_metrics": bundle["best_metrics"]}

    return {"cleaning_report": report, "retrained": retrain_summary}


@router.post("/retrain")
def trigger_retraining(
    payload: TrainingTriggerRequest,
    current_admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
) -> dict:
    bundle = train_all_models(
        run_optuna=payload.run_optuna,
        n_trials=payload.n_trials,
        train_lstm=payload.train_lstm,
        model_path=DEFAULT_MODEL_BUNDLE_PATH,
    )
    get_model_bundle(force_reload=True)
    _record_model_version(db, bundle)
    db.add(AuditLog(user_id=current_admin.id, action="MODEL_RETRAINED", detail=f"Version={bundle['version_tag']} Best={bundle['best_model_name']}"))
    db.commit()
    return {
        "version_tag": bundle["version_tag"],
        "best_model_name": bundle["best_model_name"],
        "metrics": bundle["metrics"],
        "cross_validation": bundle["cross_validation"],
    }


@router.post("/models/{version_tag}/activate")
def activate_model_version(
    version_tag: str,
    current_admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
) -> dict:
    target = db.query(ModelVersion).filter(ModelVersion.version_tag == version_tag).first()
    if not target:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Model version not found.")
    db.query(ModelVersion).update({ModelVersion.is_active: False})
    target.is_active = True
    db.add(AuditLog(user_id=current_admin.id, action="MODEL_VERSION_ACTIVATED", detail=version_tag))
    db.commit()
    return {"status": "activated", "version_tag": version_tag}


def _record_model_version(db: Session, bundle: dict) -> None:
    db.query(ModelVersion).update({ModelVersion.is_active: False})
    best = bundle["best_metrics"]
    db.add(
        ModelVersion(
            version_tag=bundle["version_tag"],
            best_model_name=bundle["best_model_name"],
            mae=best["MAE"],
            rmse=best["RMSE"],
            r2=best["R2"],
            is_synthetic=bundle["dataset_info"]["is_synthetic"],
            dataset_rows=bundle["dataset_info"]["rows"],
            metrics_json=json.dumps(bundle["metrics"]),
            is_active=True,
        )
    )
    db.commit()
