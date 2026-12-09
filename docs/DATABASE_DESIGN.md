# Database Design — SMART FARM AI

Supports **PostgreSQL + PostGIS** in production (`backend/app/database/migrations/001_init.sql`) and **SQLite** zero-config fallback locally (`backend/smart_farm_ai.db`).

## Tables
1. `users`: `id`, `full_name`, `email` (unique), `phone`, `password_hash`, `role` (`farmer|officer|admin`), `preferred_language` (`en|ta|hi`), `is_email_verified`, `is_phone_verified`, `consent_given`, `is_active`, `created_at`.
2. `verification_codes`: `id`, `user_id` (FK), `channel`, `code`, `is_used`, `expires_at`, `created_at`.
3. `farm_profiles`: `id`, `owner_id` (FK), `farm_name`, `state`, `district`, `latitude`, `longitude`, PostGIS `geom GEOGRAPHY(Point, 4326)`, `created_at`.
4. `fields`: `id`, `farm_id` (FK), `field_name`, `location_label`, `district`, `state`, `latitude`, `longitude`, `geom`, `land_area_hectares`, `soil_type`, `soil_ph`, `nitrogen`, `phosphorus`, `potassium`, `organic_carbon`, `irrigation_type`, `crop_history`, `created_at`.
5. `prediction_records`: `id`, `user_id` (FK), `field_id` (FK), `state`, `district`, `crop`, `crop_variety`, `season`, `area_hectares`, `predicted_yield_t_ha`, `interval_low_t_ha`, `interval_high_t_ha`, `total_production_tonnes`, `model_used`, `input_payload_json`, `shap_summary_json`, `created_at`.
6. `model_versions`: `id`, `version_tag`, `best_model_name`, `mae`, `rmse`, `r2`, `is_synthetic`, `dataset_rows`, `metrics_json`, `is_active`, `created_at`.
7. `dataset_uploads`: `id`, `uploaded_by_id` (FK), `filename`, `rows_initial`, `rows_clean`, `is_synthetic`, `created_at`.
8. `audit_logs`: `id`, `user_id` (FK), `action`, `detail`, `created_at`.
