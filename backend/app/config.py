"""Centralized backend settings loaded from environment variables."""

from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
BACKEND_DIR = BASE_DIR / "backend"
DATASETS_DIR = BACKEND_DIR / "datasets"
TRAINED_MODELS_DIR = BACKEND_DIR / "trained_models"

DEFAULT_DATASET_PATH = DATASETS_DIR / "historical_crop_yield_demo.csv"
SAMPLE_UPLOAD_PATH = DATASETS_DIR / "sample_upload.csv"
DEFAULT_MODEL_BUNDLE_PATH = TRAINED_MODELS_DIR / "model_bundle.pkl"
DEFAULT_LSTM_PATH = TRAINED_MODELS_DIR / "lstm_weather_model.pt"

APP_NAME = os.getenv("APP_NAME", "AI-Based Crop Yield Prediction & Smart Farming Advisor")
APP_ENV = os.getenv("APP_ENV", "development")

SECRET_KEY = os.getenv("SECRET_KEY", "dev-smart-farm-ai-jwt-secret-key-32-chars-minimum")
ENCRYPTION_KEY = os.getenv("ENCRYPTION_KEY", "dev-smart-farm-ai-aes-key-32-chars!!")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
REFRESH_TOKEN_EXPIRE_DAYS = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    f"sqlite:///{(BACKEND_DIR / 'smart_farm_ai.db').as_posix()}",
)

REDIS_URL = os.getenv("REDIS_URL", "")
CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", "")
CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", "")

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "")
NASA_POWER_BASE_URL = os.getenv("NASA_POWER_BASE_URL", "https://power.larc.nasa.gov/api/temporal/daily/point")
IMD_API_KEY = os.getenv("IMD_API_KEY", "")
SOILGRIDS_BASE_URL = os.getenv("SOILGRIDS_BASE_URL", "https://rest.isric.org/soilgrids/v2.0/properties/query")
SENTINEL_HUB_CLIENT_ID = os.getenv("SENTINEL_HUB_CLIENT_ID", "")
SENTINEL_HUB_CLIENT_SECRET = os.getenv("SENTINEL_HUB_CLIENT_SECRET", "")

SMTP_HOST = os.getenv("SMTP_HOST", "")
SMS_WEBHOOK_URL = os.getenv("SMS_WEBHOOK_URL", "")
MLFLOW_TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI", "")

CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000,http://127.0.0.1:3000",
    ).split(",")
    if origin.strip()
]
