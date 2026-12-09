"""PostgreSQL + PostGIS schema migration for production deployment."""

CREATE EXTENSION IF NOT EXISTS postgis;

CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(180) UNIQUE NOT NULL,
    phone VARCHAR(30),
    password_hash VARCHAR(256) NOT NULL,
    role VARCHAR(30) NOT NULL DEFAULT 'farmer',
    preferred_language VARCHAR(10) NOT NULL DEFAULT 'en',
    is_email_verified BOOLEAN NOT NULL DEFAULT FALSE,
    is_phone_verified BOOLEAN NOT NULL DEFAULT FALSE,
    consent_given BOOLEAN NOT NULL DEFAULT TRUE,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS verification_codes (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    channel VARCHAR(20) NOT NULL,
    code VARCHAR(32) NOT NULL,
    is_used BOOLEAN NOT NULL DEFAULT FALSE,
    expires_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS farm_profiles (
    id SERIAL PRIMARY KEY,
    owner_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    farm_name VARCHAR(140) NOT NULL,
    state VARCHAR(80) NOT NULL,
    district VARCHAR(80) NOT NULL,
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    geom GEOGRAPHY(Point, 4326),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS fields (
    id SERIAL PRIMARY KEY,
    farm_id INTEGER NOT NULL REFERENCES farm_profiles(id) ON DELETE CASCADE,
    field_name VARCHAR(120) NOT NULL,
    location_label VARCHAR(180) NOT NULL,
    district VARCHAR(80) NOT NULL,
    state VARCHAR(80) NOT NULL,
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    geom GEOGRAPHY(Point, 4326),
    land_area_hectares DOUBLE PRECISION NOT NULL,
    soil_type VARCHAR(60) NOT NULL,
    soil_ph DOUBLE PRECISION NOT NULL,
    nitrogen DOUBLE PRECISION NOT NULL DEFAULT 80.0,
    phosphorus DOUBLE PRECISION NOT NULL DEFAULT 40.0,
    potassium DOUBLE PRECISION NOT NULL DEFAULT 40.0,
    organic_carbon DOUBLE PRECISION NOT NULL DEFAULT 0.65,
    irrigation_type VARCHAR(60) NOT NULL,
    crop_history TEXT NOT NULL DEFAULT '',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS prediction_records (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    field_id INTEGER REFERENCES fields(id) ON DELETE SET NULL,
    state VARCHAR(80) NOT NULL,
    district VARCHAR(80) NOT NULL,
    crop VARCHAR(80) NOT NULL,
    crop_variety VARCHAR(80) NOT NULL DEFAULT 'Standard',
    season VARCHAR(40) NOT NULL,
    area_hectares DOUBLE PRECISION NOT NULL,
    predicted_yield_t_ha DOUBLE PRECISION NOT NULL,
    interval_low_t_ha DOUBLE PRECISION NOT NULL,
    interval_high_t_ha DOUBLE PRECISION NOT NULL,
    total_production_tonnes DOUBLE PRECISION NOT NULL,
    model_used VARCHAR(80) NOT NULL,
    input_payload_json TEXT NOT NULL,
    shap_summary_json TEXT NOT NULL DEFAULT '[]',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS model_versions (
    id SERIAL PRIMARY KEY,
    version_tag VARCHAR(60) UNIQUE NOT NULL,
    best_model_name VARCHAR(80) NOT NULL,
    mae DOUBLE PRECISION NOT NULL,
    rmse DOUBLE PRECISION NOT NULL,
    r2 DOUBLE PRECISION NOT NULL,
    is_synthetic BOOLEAN NOT NULL DEFAULT TRUE,
    dataset_rows INTEGER NOT NULL,
    metrics_json TEXT NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS dataset_uploads (
    id SERIAL PRIMARY KEY,
    uploaded_by_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    filename VARCHAR(180) NOT NULL,
    rows_initial INTEGER NOT NULL,
    rows_clean INTEGER NOT NULL,
    is_synthetic BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS audit_logs (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    action VARCHAR(120) NOT NULL,
    detail TEXT NOT NULL DEFAULT '',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_farm_geom ON farm_profiles USING GIST (geom);
CREATE INDEX IF NOT EXISTS idx_field_geom ON fields USING GIST (geom);
CREATE INDEX IF NOT EXISTS idx_predictions_user ON prediction_records (user_id, created_at DESC);
