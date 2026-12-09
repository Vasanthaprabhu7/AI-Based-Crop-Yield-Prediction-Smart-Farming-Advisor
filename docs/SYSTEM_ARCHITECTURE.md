# System Architecture — SMART FARM AI

```
+-------------------------------------------------------------------+
|                     React + Vite + Material UI                    |
|   Farmer Dashboard  |  Officer Dashboard (Leaflet) | Admin Panel  |
|   Multilingual i18n (English / Tamil / Hindi) + Chart.js + Axios  |
+---------------------------------+---------------------------------+
                                  | HTTPS / REST (JWT + Refresh)
                                  v
+-------------------------------------------------------------------+
|                   FastAPI Backend (backend/app/)                  |
|  Auth & RBAC (PBKDF2 + JWT + AES helpers) | Rate Limiter | /metrics|
|  Farms & Fields | Predictions | Advisor | Integrations | Admin    |
+-------+-------------------------+------------------------+--------+
        |                         |                        |
        v                         v                        v
+---------------+    +--------------------------+   +---------------+
| SQLAlchemy    |    | ML & DL Engine           |   | Celery+Redis  |
| PostgreSQL +  |    | FeatureEng + ColumnTf    |   | External APIs |
| PostGIS /     |    | Linear/Ridge/RF/XGB/     |   | (IMD, NASA,   |
| SQLite (dev)  |    | LGBM/CatBoost/Stack/LSTM |   | OWM, SoilGrids|
+---------------+    | Optuna + SHAP + Conformal|   | Sentinel-2)   |
                     +--------------------------+   +---------------+
```

## Security & Data Isolation
- Passwords hashed with PBKDF2-HMAC-SHA256 + per-user random salt.
- OAuth2 Password Flow + JWT access/refresh tokens (`PyJWT`).
- Strict ownership checks on farm profiles, fields, and prediction history; Admin/Officer endpoints guarded by `require_roles(...)`.
- Sliding-window rate limiter on authentication endpoints and GDPR-aligned `DELETE /api/v1/auth/me`.
