# AI-Based Crop Yield Prediction & Smart Farming Advisor (`SMART FARM AI`)

> Full-stack agricultural decision-support platform combining a **React + Vite + Material UI + Chart.js + Leaflet** frontend, a **FastAPI + SQLAlchemy + Celery/Redis** backend, and an **8-model Machine Learning & Deep Learning pipeline** with **Optuna**, **SHAP explainability**, **split-conformal prediction intervals**, **English / Tamil / Hindi** UI support, and **ReportLab PDF** reporting.

---

## 1. Project Folder Structure
```text
├── frontend/                              # React + Vite + Material UI + Leaflet + Chart.js
│   ├── src/
│   │   ├── components/                    # Navbar, MetricCard, Charts, DistrictLeafletMap
│   │   ├── contexts/                      # AuthContext, LanguageContext
│   │   ├── dashboards/                    # FarmerDashboard, OfficerDashboard, AdminDashboard
│   │   ├── hooks/                         # useAuth
│   │   ├── localization/                  # translations.js (English, Tamil, Hindi)
│   │   ├── pages/                         # LoginPage, RegisterPage, FarmsPage, PredictionPage, AdvisorPage
│   │   └── services/                      # api.js (Axios + JWT refresh interceptor)
│   ├── package.json
│   └── vite.config.js
│
├── backend/
│   ├── app/
│   │   ├── api/                           # auth.py, farms.py, predictions.py, advisor.py, integrations.py, admin.py
│   │   ├── authentication/                # security.py (PBKDF2, JWT access/refresh, OAuth2, RBAC, AES helpers)
│   │   ├── database/                      # session.py, migrations/001_init.sql (PostgreSQL+PostGIS)
│   │   ├── models/                        # db_models.py
│   │   ├── schemas/                       # pydantic_schemas.py
│   │   ├── services/                      # external_data.py, cache_tasks.py (Redis/Celery), rate_limiter.py
│   │   ├── ml/                            # dataset.py, preprocessing.py, train_pipeline.py, predictor.py
│   │   ├── advisor/                       # engine.py (Recommendations, Alerts, What-If, Cost-Benefit)
│   │   ├── reports/                       # pdf_report.py (ReportLab + Matplotlib + SHAP)
│   │   ├── config.py
│   │   └── main.py
│   ├── datasets/                          # historical_crop_yield_demo.csv, sample_upload.csv
│   ├── trained_models/                    # model_bundle.pkl, lstm_weather_model.pt
│   ├── notebooks/                         # generate_presentation.py
│   ├── tests/                             # test_api_and_ml.py
│   └── requirements.txt
│
├── docs/                                  # PROJECT_REPORT.md, SYSTEM_ARCHITECTURE.md, API_DOCUMENTATION.md, DATABASE_DESIGN.md, ML_MODEL_DOCUMENTATION.md
├── deployment/                            # Dockerfile.backend, Dockerfile.frontend, docker-compose.yml, nginx.conf, prometheus.yml, aws-ec2-deploy.sh
├── .github/workflows/ci.yml               # Automated CI pipeline
├── .env.example
├── SMART_FARM_AI_Presentation.pptx        # Final presentation slide deck
└── AI_Based_Crop_Yield_Prediction_Complete_Project.pdf
```
*(The earlier standalone Streamlit prototype files `app.py`, `pages/`, `src/`, `data/`, `models/`, `tests/` remain available alongside the full-stack platform.)*

---

## 2. Installation & Running Locally

### Backend (FastAPI + ML Pipeline)
```powershell
# 1. Install backend dependencies
pip install -r backend/requirements.txt

# 2. Configure environment (optional for local SQLite dev; copy .env.example to .env for API keys/PostgreSQL)
Copy-Item .env.example .env

# 3. Train & save all 8 ML/DL models
python -m backend.app.ml.train_pipeline

# 4. Run FastAPI server (http://127.0.0.1:8000 | Swagger: http://127.0.0.1:8000/docs)
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

### Frontend (React + Vite + Material UI)
```powershell
Set-Location frontend
npm install
npm run dev
# Open http://localhost:5173
```

### Demo Accounts (Seeded Automatically on Local Startup)
| Role | Email | Password |
| --- | --- | --- |
| Farmer | `farmer@smartfarm.ai` | `Farmer@123` |
| Agricultural Officer | `officer@smartfarm.ai` | `Officer@123` |
| Admin | `admin@smartfarm.ai` | `Admin@123` |

---

## 3. Model Evaluation Summary (Synthetic Multi-Year Demo Dataset)
Trained on `backend/datasets/historical_crop_yield_demo.csv` (1,800 synthetic records, temporal split `Year < 2024` train / `>= 2024` test):

| Model | MAE | RMSE | R² |
| --- | ---: | ---: | ---: |
| Linear Regression | 2.7603 | 5.6343 | 0.9457 |
| Ridge Regression | 2.7636 | 5.6280 | 0.9458 |
| Random Forest | 1.6020 | 4.4685 | 0.9658 |
| XGBoost | 1.2627 | 3.6351 | 0.9774 |
| LightGBM | 1.4035 | 3.8399 | 0.9748 |
| CatBoost *(Selected Best)* | 1.3162 | 3.3416 | 0.9809 |
| Stacking Ensemble | 1.3662 | 3.9586 | 0.9732 |
| PyTorch LSTM (Weather Sequence) | 3.3303 | 7.0442 | 0.9151 |

> **Transparency Notice**: These metrics reflect the synthetic demonstration dataset (`historical_crop_yield_demo.csv`), **not** real agricultural survey validation. Upload verified regional CSV datasets in the Admin Control Panel before operational deployment.

---

## 4. Testing & Deployment
```powershell
# Run full-stack backend tests (Auth, RBAC, Farms, ML/SHAP, Advisor, What-If, Cost-Benefit, PDF, CSV Upload)
python -m pytest backend/tests -v

# Build React production bundle
Set-Location frontend; npm run build

# Docker full-stack deployment (PostgreSQL+PostGIS, Redis, FastAPI, Celery, NGINX, Prometheus, Grafana)
docker compose -f deployment/docker-compose.yml up -d --build
```
See `docs/` for detailed [Architecture](docs/SYSTEM_ARCHITECTURE.md), [API Docs](docs/API_DOCUMENTATION.md), [Database Design](docs/DATABASE_DESIGN.md), and [ML Documentation](docs/ML_MODEL_DOCUMENTATION.md).
