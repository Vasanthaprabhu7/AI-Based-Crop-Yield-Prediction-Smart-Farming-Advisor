"""Pydantic request and response schemas for the SMART FARM AI REST API."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, EmailStr, Field, field_validator


class UserRegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=30)
    password: str = Field(min_length=8, max_length=128)
    role: Literal["farmer", "officer", "admin"] = "farmer"
    preferred_language: Literal["en", "ta", "hi"] = "en"
    consent_given: bool = True


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class VerifyCodeRequest(BaseModel):
    channel: Literal["email", "phone"]
    code: str = Field(min_length=4, max_length=16)


class UserProfileUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    phone: str | None = Field(default=None, max_length=30)
    preferred_language: Literal["en", "ta", "hi"] | None = None


class UserResponse(BaseModel):
    id: int
    full_name: str
    email: str
    phone: str | None
    role: str
    preferred_language: str
    is_email_verified: bool
    is_phone_verified: bool
    consent_given: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class TokenPairResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse


class FarmCreateRequest(BaseModel):
    farm_name: str = Field(min_length=2, max_length=140)
    state: str = Field(min_length=2, max_length=80)
    district: str = Field(min_length=2, max_length=80)
    latitude: float | None = Field(default=None, ge=-90.0, le=90.0)
    longitude: float | None = Field(default=None, ge=-180.0, le=180.0)


class FieldCreateRequest(BaseModel):
    field_name: str = Field(min_length=2, max_length=120)
    location_label: str = Field(min_length=2, max_length=180)
    district: str = Field(min_length=2, max_length=80)
    state: str = Field(min_length=2, max_length=80)
    latitude: float | None = Field(default=None, ge=-90.0, le=90.0)
    longitude: float | None = Field(default=None, ge=-180.0, le=180.0)
    land_area_hectares: float = Field(gt=0.0, le=10000.0)
    soil_type: str = Field(min_length=2, max_length=60)
    soil_ph: float = Field(ge=3.5, le=9.5)
    nitrogen: float = Field(default=80.0, ge=0.0, le=350.0)
    phosphorus: float = Field(default=40.0, ge=0.0, le=250.0)
    potassium: float = Field(default=40.0, ge=0.0, le=350.0)
    organic_carbon: float = Field(default=0.65, ge=0.05, le=5.0)
    irrigation_type: str = Field(min_length=2, max_length=60)
    crop_history: str = ""


class YieldPredictionRequest(BaseModel):
    field_id: int | None = None
    state: str = Field(min_length=2, max_length=80)
    district: str = Field(min_length=2, max_length=80)
    crop: str = Field(min_length=2, max_length=80)
    crop_variety: str = Field(default="Standard", min_length=1, max_length=80)
    season: str = Field(min_length=2, max_length=40)
    soil_type: str = Field(min_length=2, max_length=60)
    soil_ph: float = Field(ge=3.5, le=9.5)
    organic_carbon: float = Field(default=0.65, ge=0.05, le=5.0)
    nitrogen: float = Field(ge=0.0, le=350.0)
    phosphorus: float = Field(ge=0.0, le=250.0)
    potassium: float = Field(ge=0.0, le=350.0)
    rainfall_mm: float = Field(ge=0.0, le=4500.0)
    temperature_c: float = Field(ge=-5.0, le=52.0)
    humidity: float = Field(ge=5.0, le=100.0)
    solar_radiation: float = Field(default=18.5, ge=1.0, le=35.0)
    ndvi: float = Field(default=0.58, ge=-0.2, le=1.0)
    area_hectares: float = Field(gt=0.0, le=10000.0)
    irrigation: str = Field(min_length=2, max_length=60)
    fertilizer_used: str = Field(min_length=2, max_length=60)
    sowing_month: str = Field(min_length=3, max_length=20)
    year: int = Field(default=2026, ge=1990, le=2035)
    model_override: str | None = None

    @field_validator("state", "district", "crop", "season", "soil_type", "irrigation", "fertilizer_used", "sowing_month")
    @classmethod
    def _strip_non_empty(cls, v: str) -> str:
        s = v.strip()
        if not s:
            raise ValueError("Field must not be blank.")
        return s


class WhatIfRequest(BaseModel):
    baseline: YieldPredictionRequest
    rainfall_mm: float = Field(ge=0.0, le=4500.0)
    nitrogen: float = Field(ge=0.0, le=350.0)
    phosphorus: float = Field(ge=0.0, le=250.0)
    potassium: float = Field(ge=0.0, le=350.0)
    irrigation: str = Field(min_length=2, max_length=60)
    fertilizer_used: str = Field(min_length=2, max_length=60)
    sowing_month: str = Field(min_length=3, max_length=20)


class CostBenefitRequest(BaseModel):
    crop: str
    predicted_yield_t_ha: float = Field(gt=0.0)
    area_hectares: float = Field(gt=0.0)
    crop_price_per_tonne: float = Field(gt=0.0, description="User-configurable market price per tonne")
    fertilizer_cost_per_ha: float = Field(ge=0.0)
    irrigation_cost_per_ha: float = Field(ge=0.0)
    other_input_cost_per_ha: float = Field(ge=0.0)


class CropRecommendationRequest(BaseModel):
    state: str = "Tamil Nadu"
    district: str = "Thanjavur"
    soil_type: str
    soil_ph: float = Field(ge=3.5, le=9.5)
    nitrogen: float = Field(ge=0.0, le=350.0)
    phosphorus: float = Field(ge=0.0, le=250.0)
    potassium: float = Field(ge=0.0, le=350.0)
    rainfall_mm: float = Field(ge=0.0, le=4500.0)
    temperature_c: float = Field(ge=-5.0, le=52.0)
    humidity: float = Field(ge=5.0, le=100.0)
    top_n: int = Field(default=5, ge=1, le=10)


class AdvisoryFullRequest(BaseModel):
    prediction_input: YieldPredictionRequest
    cost_config: CostBenefitRequest | None = None
    language: Literal["en", "ta", "hi"] = "en"


class ExternalWeatherQuery(BaseModel):
    latitude: float = Field(ge=-90.0, le=90.0)
    longitude: float = Field(ge=-180.0, le=180.0)
    provider: Literal["nasa_power", "openweathermap", "imd"] = "nasa_power"


class TrainingTriggerRequest(BaseModel):
    run_optuna: bool = False
    n_trials: int = Field(default=8, ge=3, le=30)
    train_lstm: bool = True
