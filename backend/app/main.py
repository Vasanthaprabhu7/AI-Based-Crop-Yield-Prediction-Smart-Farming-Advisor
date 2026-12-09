"""FastAPI application entrypoint for AI-Based Crop Yield Prediction & Smart Farming Advisor."""

from __future__ import annotations

import json
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

from backend.app.api import admin, advisor, auth, farms, integrations, predictions
from backend.app.authentication.security import hash_password
from backend.app.config import APP_NAME, CORS_ORIGINS
from backend.app.database.session import SessionLocal, init_db
from backend.app.ml.predictor import get_model_bundle
from backend.app.models.db_models import FarmProfile, Field, ModelVersion, User

REQUEST_COUNT = Counter("smartfarm_http_requests_total", "Total HTTP requests", ["method", "path", "status"])
REQUEST_LATENCY = Histogram("smartfarm_http_request_duration_seconds", "Request latency", ["path"])


def _seed_demo_accounts_and_model() -> None:
    """Ensure demo Farmer, Officer, Admin accounts and initial ModelVersion row exist."""
    bundle = get_model_bundle()
    with SessionLocal() as db:
        demo_users = [
            ("Demo Farmer (Ramesh)", "farmer@smartfarm.ai", "+91-9000000001", "Farmer@123", "farmer", "ta"),
            ("Agri Officer (Dr. Priya)", "officer@smartfarm.ai", "+91-9000000002", "Officer@123", "officer", "en"),
            ("System Admin", "admin@smartfarm.ai", "+91-9000000003", "Admin@123", "admin", "en"),
        ]
        farmer_user = None
        for name, email, phone, pwd, role, lang in demo_users:
            u = db.query(User).filter(User.email == email).first()
            if not u:
                u = User(
                    full_name=name,
                    email=email,
                    phone=phone,
                    password_hash=hash_password(pwd),
                    role=role,
                    preferred_language=lang,
                    is_email_verified=True,
                    is_phone_verified=True,
                    consent_given=True,
                )
                db.add(u)
                db.commit()
                db.refresh(u)
            if role == "farmer":
                farmer_user = u

        if farmer_user and not db.query(FarmProfile).filter(FarmProfile.owner_id == farmer_user.id).first():
            farm = FarmProfile(
                owner_id=farmer_user.id,
                farm_name="Cauvery Delta Demo Farm",
                state="Tamil Nadu",
                district="Thanjavur",
                latitude=10.7870,
                longitude=79.1378,
            )
            db.add(farm)
            db.commit()
            db.refresh(farm)
            db.add(
                Field(
                    farm_id=farm.id,
                    field_name="East Paddy Plot A",
                    location_label="Orathanadu Block, Thanjavur",
                    district="Thanjavur",
                    state="Tamil Nadu",
                    latitude=10.631,
                    longitude=79.254,
                    land_area_hectares=3.5,
                    soil_type="Alluvial",
                    soil_ph=6.4,
                    nitrogen=92.0,
                    phosphorus=44.0,
                    potassium=46.0,
                    organic_carbon=0.74,
                    irrigation_type="Canal",
                    crop_history="Rice (Kharif 2024), Groundnut (Rabi 2025)",
                )
            )
            db.commit()

        if not db.query(ModelVersion).filter(ModelVersion.version_tag == bundle["version_tag"]).first():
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


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    _seed_demo_accounts_and_model()
    yield


app = FastAPI(
    title=APP_NAME,
    version="1.0.0",
    description="Full-stack FastAPI backend for AI-Based Crop Yield Prediction & Smart Farming Advisor.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def prometheus_middleware(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    elapsed = time.perf_counter() - start
    REQUEST_COUNT.labels(request.method, request.url.path, str(response.status_code)).inc()
    REQUEST_LATENCY.labels(request.url.path).observe(elapsed)
    return response


@app.get("/health")
def health_check() -> dict:
    return {"status": "ok", "service": APP_NAME}


@app.get("/metrics")
def prometheus_metrics() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


app.include_router(auth.router)
app.include_router(farms.router)
app.include_router(predictions.router)
app.include_router(advisor.router)
app.include_router(integrations.router)
app.include_router(admin.router)
