"""Page 2: Transparent Crop Recommendation System."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from src.config import NUMERIC_BOUNDS, SOIL_TYPES, t
from src.recommendations import recommend_crops
from src.ui_shared import (
    ensure_app_state,
    get_lang,
    inject_custom_css,
    render_hero_header,
    render_metric_card,
)


def render_page() -> None:
    """Render the Crop Recommendation inputs and transparent suitability breakdown."""
    ensure_app_state()
    inject_custom_css()
    lang = get_lang()

    render_hero_header(f"🌱 {t('nav_recommendation', lang)}")

    df: pd.DataFrame = st.session_state["dataset"]
    soil_options = sorted(df["Soil_Type"].unique().tolist()) if not df.empty else SOIL_TYPES

    st.subheader(f"🧪 {t('soil_climate_profile', lang)}")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        soil_type = st.selectbox(t("soil_type_label", lang), options=soil_options, index=0, key="rec_soil")
        nitrogen = st.number_input(
            t("nitrogen_label", lang),
            min_value=float(NUMERIC_BOUNDS["Nitrogen"][0]),
            max_value=float(NUMERIC_BOUNDS["Nitrogen"][1]),
            value=85.0,
            step=5.0,
            key="rec_n",
        )
    with c2:
        soil_ph = st.number_input(
            t("soil_ph_label", lang),
            min_value=float(NUMERIC_BOUNDS["Soil_pH"][0]),
            max_value=float(NUMERIC_BOUNDS["Soil_pH"][1]),
            value=6.4,
            step=0.1,
            key="rec_ph",
        )
        phosphorus = st.number_input(
            t("phosphorus_label", lang),
            min_value=float(NUMERIC_BOUNDS["Phosphorus"][0]),
            max_value=float(NUMERIC_BOUNDS["Phosphorus"][1]),
            value=45.0,
            step=2.0,
            key="rec_p",
        )
    with c3:
        rainfall_mm = st.number_input(
            t("rainfall_label", lang),
            min_value=float(NUMERIC_BOUNDS["Rainfall_mm"][0]),
            max_value=float(NUMERIC_BOUNDS["Rainfall_mm"][1]),
            value=900.0,
            step=25.0,
            key="rec_rain",
        )
        potassium = st.number_input(
            t("potassium_label", lang),
            min_value=float(NUMERIC_BOUNDS["Potassium"][0]),
            max_value=float(NUMERIC_BOUNDS["Potassium"][1]),
            value=45.0,
            step=2.0,
            key="rec_k",
        )
    with c4:
        temperature_c = st.number_input(
            t("temperature_label", lang),
            min_value=float(NUMERIC_BOUNDS["Temperature_C"][0]),
            max_value=float(NUMERIC_BOUNDS["Temperature_C"][1]),
            value=26.0,
            step=0.5,
            key="rec_temp",
        )
        humidity = st.number_input(
            t("humidity_label", lang),
            min_value=float(NUMERIC_BOUNDS["Humidity"][0]),
            max_value=float(NUMERIC_BOUNDS["Humidity"][1]),
            value=68.0,
            step=1.0,
            key="rec_hum",
        )

    if st.button(f"🌱 {t('recommend_btn', lang)}", type="primary", use_container_width=True):
        recs = recommend_crops(
            soil_type=soil_type,
            soil_ph=soil_ph,
            nitrogen=nitrogen,
            phosphorus=phosphorus,
            potassium=potassium,
            rainfall_mm=rainfall_mm,
            temperature_c=temperature_c,
            humidity=humidity,
            df=df,
            top_n=5,
        )
        st.session_state["latest_recommendations"] = recs

    recs = st.session_state.get("latest_recommendations")
    if recs:
        st.markdown("---")
        top = recs[0]
        st.subheader(f"🏆 {t('top_recommended_crop', lang)}")
        m1, m2, m3 = st.columns(3)
        with m1:
            render_metric_card(t("recommended_crop_label", lang), top["crop"], top["source"])
        with m2:
            render_metric_card(t("suitability_score_label", lang), f"{top['suitability_score']:.1f} / 100", f"Water Demand: {top['water_demand']}")
        with m3:
            avg_y = f"{top['dataset_avg_yield']:.2f} t/ha" if top.get("dataset_avg_yield") is not None else "N/A"
            render_metric_card(t("dataset_avg_yield_label", lang), avg_y, "Observed in active dataset")

        st.markdown(
            f"""
            <div class="sf-section-box">
                <strong>Why {top['crop']} is recommended:</strong> {top['reason']}<br><br>
                <strong>Suitable Soil Conditions:</strong> {top['suitable_soil_conditions']}<br>
                <strong>Rainfall Suitability:</strong> {top['rainfall_suitability']}<br>
                <strong>Temperature Suitability:</strong> {top['temperature_suitability']}
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.subheader(f"📋 {t('top_alternatives_heading', lang)}")
        rec_df = pd.DataFrame(
            [
                {
                    "Rank": i + 1,
                    "Recommended Crop": r["crop"],
                    "Suitability Score (/100)": r["suitability_score"],
                    "Suitable Soil Conditions": r["suitable_soil_conditions"],
                    "Rainfall Suitability": r["rainfall_suitability"],
                    "Temperature Suitability": r["temperature_suitability"],
                    "Reason": r["reason"],
                }
                for i, r in enumerate(recs)
            ]
        )
        st.dataframe(rec_df, use_container_width=True, hide_index=True)

        fig = px.bar(
            rec_df,
            x="Recommended Crop",
            y="Suitability Score (/100)",
            color="Suitability Score (/100)",
            color_continuous_scale="Greens",
            title=t("chart_rec_score", lang),
            text_auto=".1f",
        )
        fig.update_layout(
            template="plotly_white",
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            font=dict(color="#1B2A22"),
            title=dict(font=dict(size=15, color="#14452F")),
            height=360,
        )
        st.plotly_chart(fig, use_container_width=True, theme=None)

        st.warning(t("rec_disclaimer", lang))


render_page()
