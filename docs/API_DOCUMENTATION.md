# API Documentation — SMART FARM AI (FastAPI)

Base URL: `http://127.0.0.1:8000` (Interactive OpenAPI docs available at `/docs`).

## Authentication (`/api/v1/auth`)
- `POST /api/v1/auth/register` — Register Farmer or Officer (returns JWT pair + verification code).
- `POST /api/v1/auth/login` — Authenticate via JSON (`email`, `password`).
- `POST /api/v1/auth/token` — OAuth2 Password Flow (`username`, `password`).
- `POST /api/v1/auth/refresh` — Exchange refresh token for a new token pair.
- `POST /api/v1/auth/verify` — Verify email or phone code.
- `GET /api/v1/auth/me` | `PATCH /api/v1/auth/me` | `DELETE /api/v1/auth/me` — Profile view, update, GDPR deletion.

## Farms & Fields (`/api/v1/farms`)
- `GET /api/v1/farms/` — List owned farms & fields (all for Officers/Admins).
- `POST /api/v1/farms/` — Create farm profile.
- `POST /api/v1/farms/{farm_id}/fields` — Add soil/area/crop field to owned farm.
- `DELETE /api/v1/farms/fields/{field_id}` — Remove owned field.

## Predictions & Analytics (`/api/v1/predictions`)
- `GET /api/v1/predictions/metadata` — Active model version, 8-model evaluation table, CV metrics, category options.
- `POST /api/v1/predictions/yield` — Predict yield (`t/ha`), 90% split-conformal prediction interval, total production, and SHAP drivers.
- `GET /api/v1/predictions/history` — Prediction log (scoped to farmer or global for Officer/Admin).
- `GET /api/v1/predictions/officer-analytics` — District map coordinates, yearly trend, crop/season summaries (`officer`, `admin`).

## Smart Farming Advisor (`/api/v1/advisor`)
- `POST /api/v1/advisor/recommend-crops` — Ranked crop & variety suitability scores.
- `POST /api/v1/advisor/full-advisory` — Combined prediction, NPK/pH fertilizer, irrigation, sowing, alerts, and cost-benefit.
- `POST /api/v1/advisor/what-if` — Simulate changes to rainfall, NPK, irrigation, fertilizer, and sowing month.
- `POST /api/v1/advisor/cost-benefit` — Configurable revenue, input costs, and net benefit.
- `POST /api/v1/advisor/report-pdf` — Stream ReportLab + Matplotlib PDF advisory report with SHAP chart.

## External Integrations (`/api/v1/integrations`)
- `GET /api/v1/integrations/status` — Configuration status of OpenWeatherMap, IMD, NASA POWER, SoilGrids, Sentinel-2, SMTP/SMS.
- `POST /api/v1/integrations/weather` | `GET /api/v1/integrations/soil` | `GET /api/v1/integrations/ndvi`.

## Admin Control Panel (`/api/v1/admin`)
- `GET /api/v1/admin/overview` — User/prediction counts, model versions, uploads, audit logs.
- `POST /api/v1/admin/upload-dataset` — Validate/clean CSV and optionally retrain.
- `POST /api/v1/admin/retrain` — Retrain all 8 models (optional Optuna + LSTM).
- `POST /api/v1/admin/models/{version_tag}/activate` — Activate model version.
