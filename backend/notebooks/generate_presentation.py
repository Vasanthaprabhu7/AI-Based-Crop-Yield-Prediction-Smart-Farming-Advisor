"""Generate the final SMART FARM AI PowerPoint presentation deck (deliverable #30)."""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

from backend.app.ml.predictor import get_model_bundle

DARK_GREEN = RGBColor(0x14, 0x45, 0x2F)
PRIMARY_GREEN = RGBColor(0x1B, 0x5E, 0x20)
TEXT_DARK = RGBColor(0x1F, 0x29, 0x37)


def _add_slide(prs: Presentation, title: str, bullets: list[str]) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title_shape = slide.shapes.title
    title_shape.text = title
    for p in title_shape.text_frame.paragraphs:
        p.font.bold = True
        p.font.size = Pt(26)
        p.font.color.rgb = DARK_GREEN

    body = slide.placeholders[1].text_frame
    body.clear()
    for idx, line in enumerate(bullets):
        p = body.paragraphs[0] if idx == 0 else body.add_paragraph()
        p.text = line
        p.font.size = Pt(16)
        p.font.color.rgb = TEXT_DARK
        p.space_after = Pt(8)


def build_presentation(output_path: Path) -> Path:
    bundle = get_model_bundle()
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Title slide
    s0 = prs.slides.add_slide(prs.slide_layouts[0])
    s0.shapes.title.text = "AI-Based Crop Yield Prediction & Smart Farming Advisor"
    for p in s0.shapes.title.text_frame.paragraphs:
        p.font.bold = True
        p.font.size = Pt(34)
        p.font.color.rgb = PRIMARY_GREEN
    s0.placeholders[1].text = "SMART FARM AI — Full-Stack Agricultural Decision Support Platform\nReact + Vite + Material UI | FastAPI + PostgreSQL/PostGIS | 8 ML/DL Models + SHAP"

    _add_slide(
        prs,
        "1. Problem Statement & Objectives",
        [
            "Farmers lack unified tools combining soil NPK/pH, seasonal weather, and ML yield forecasting.",
            "Objective: Predict crop yield (t/ha) & total production with calibrated uncertainty intervals.",
            "Support 3 distinct roles: Farmer, Agricultural Officer, and System Admin.",
            "Accessible multilingual interface in English, Tamil, and Hindi.",
        ],
    )
    _add_slide(
        prs,
        "2. Full-Stack System Architecture",
        [
            "Frontend: React 18, Vite, Material UI, Chart.js, Leaflet district maps, Axios JWT interceptor.",
            "Backend: FastAPI REST API, PBKDF2 + OAuth2/JWT auth, RBAC, sliding-window rate limiter, Prometheus /metrics.",
            "Database & Async: PostgreSQL + PostGIS (SQLite dev fallback), Redis cache + Celery worker.",
            "External Integrations: IMD, NASA POWER, OpenWeatherMap, SoilGrids, Sentinel-2 NDVI adapters.",
        ],
    )
    _add_slide(
        prs,
        "3. Feature Engineering & Multi-Model ML Pipeline",
        [
            "Derived features: Growing Degree Days, Rainfall Deficit, Dry Spell Length, Soil Fertility Index.",
            "Temporal split (Year < 2024 train / >= 2024 test) + GroupKFold CV by Year & District.",
            "8 Models Evaluated: Linear, Ridge, Random Forest, XGBoost, LightGBM, CatBoost, Stacking Ensemble, PyTorch LSTM.",
            f"Best Selected Model (Demo Dataset): {bundle['best_model_name']} | R² = {bundle['best_metrics']['R2']} | RMSE = {bundle['best_metrics']['RMSE']}",
        ],
    )

    metrics_lines = [
        f"{m['Model']}: MAE={m['MAE']} | RMSE={m['RMSE']} | R²={m['R2']}"
        for m in bundle.get("metrics", [])
    ]
    _add_slide(prs, "4. Model Evaluation Benchmark (Synthetic Demo Data)", metrics_lines)

    _add_slide(
        prs,
        "5. Smart Farming Advisor, SHAP & PDF Reports",
        [
            "SHAP TreeExplainer highlights positive and negative yield drivers per prediction.",
            "90% split-conformal prediction intervals calibrated on held-out calibration data.",
            "Crop & variety recommendation, sowing window, NPK/pH, irrigation, weather risk alerts.",
            "Interactive What-If Yield Simulator, configurable Cost-Benefit Estimator, and ReportLab PDF export.",
        ],
    )
    _add_slide(
        prs,
        "6. Deployment, CI/CD & Testing",
        [
            "Docker Compose stack: PostGIS, Redis, FastAPI, Celery worker, NGINX React frontend, Prometheus, Grafana.",
            "GitHub Actions CI workflow running backend pytest suite and Vite production build.",
            "Automated pytest suite verifies auth, RBAC, farm isolation, ML/SHAP, advisor, What-If, PDF, and CSV upload.",
            "Honest data transparency: demo metrics labeled synthetic until verified regional CSVs are uploaded.",
        ],
    )

    prs.save(str(output_path))
    return output_path


if __name__ == "__main__":
    out = Path("SMART_FARM_AI_Presentation.pptx")
    build_presentation(out)
    print("Generated presentation:", out.resolve())
