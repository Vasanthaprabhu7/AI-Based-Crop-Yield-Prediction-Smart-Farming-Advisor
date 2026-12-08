"""Page 5: Project Documentation, Architecture, and Responsible AI Transparency."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.config import REQUIRED_COLUMNS, t
from src.ui_shared import (
    ensure_app_state,
    get_lang,
    inject_custom_css,
    render_hero_header,
)


def render_page() -> None:
    """Render comprehensive project overview, architecture, and disclaimers."""
    ensure_app_state()
    inject_custom_css()
    lang = get_lang()

    render_hero_header(f"ℹ️ {t('nav_about', lang)}")

    bundle: dict = st.session_state["model_bundle"]
    ds_info = bundle.get("dataset_info", {})

    st.subheader(f"🎯 {t('about_overview_heading', lang)}")
    st.write(
        "**SMART FARM AI** is a modular Python and Streamlit application built to demonstrate how "
        "machine learning regression pipelines and transparent agronomic decision rules can assist "
        "with crop yield estimation, preliminary crop selection, soil/irrigation advisory, and interactive data analytics."
    )

    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f"### 🏗️ {t('about_arch_heading', lang)}")
        st.markdown(
            """
            1. **Data Layer (`src/data_preprocessing.py`)**: CSV ingestion, schema validation, duplicate removal, missing value imputation, IQR/domain outlier handling, and leak-free `ColumnTransformer` preprocessing.
            2. **ML Engine (`src/train_model.py`, `src/prediction.py`)**: Trains and compares `RandomForestRegressor` and `GradientBoostingRegressor` on reproducible train/test splits, persists the best pipeline via `joblib`, and logs predictions optionally to SQLite.
            3. **Advisory Engine (`src/recommendations.py`)**: Transparent dataset-pattern crop suitability scoring, NPK/pH checks, irrigation guidance, sowing windows, and weather alerts.
            4. **Visualization & Reporting (`src/visualization.py`, `src/report_generator.py`)**: Interactive Plotly charts and downloadable ReportLab PDF advisory reports.
            5. **UI Layer (`app.py`, `pages/*.py`)**: Green-and-white Streamlit dashboard with English/Tamil toggle.
            """
        )
    with c2:
        st.markdown(f"### 📊 {t('about_details_heading', lang)}")
        st.write(f"- **Dataset Type:** {'Synthetic Demonstration Dataset' if ds_info.get('is_synthetic', True) else 'User-Uploaded External CSV'}")
        st.write(f"- **Cleaned Rows:** {ds_info.get('rows', 0):,} (Train: {ds_info.get('train_rows', 0):,}, Test: {ds_info.get('test_rows', 0):,})")
        st.write(f"- **Selected Model:** {bundle.get('best_model_name', 'N/A')}")
        st.write(f"- **Trained Timestamp:** {ds_info.get('trained_at', 'N/A')}")

        metrics_df = pd.DataFrame(bundle.get("metrics", []))
        if not metrics_df.empty:
            st.dataframe(metrics_df, use_container_width=True, hide_index=True)

    st.markdown(f"### 🧾 {t('about_schema_heading', lang)}")
    st.code(", ".join(REQUIRED_COLUMNS), language="text")

    st.warning(
        "**Important Transparency & Safety Notice:** The default dataset bundled with this application is a "
        "synthetic demonstration dataset generated for software prototyping and academic demonstration. "
        "It is not real agricultural survey data, and models trained on synthetic data are not validated "
        "for real-world agronomic decisions. Always upload verified regional datasets and consult local "
        "agricultural extension experts before making field investments."
    )


render_page()
