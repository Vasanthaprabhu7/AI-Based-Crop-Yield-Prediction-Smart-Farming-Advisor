"""Page 4: Interactive Exploratory Data Analysis & Analytics Dashboard."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.config import t
from src.ui_shared import (
    ensure_app_state,
    get_lang,
    inject_custom_css,
    render_hero_header,
    render_metric_card,
)
from src.visualization import (
    plot_correlation_heatmap,
    plot_crop_average_yield,
    plot_crop_distribution,
    plot_crop_production_comparison,
    plot_district_yield_analysis,
    plot_model_comparison,
    plot_nutrient_distribution,
    plot_rainfall_vs_yield,
    plot_soil_ph_distribution,
    plot_soil_type_analysis,
    plot_temperature_vs_yield,
)


def render_page() -> None:
    """Render dynamic multi-filter Analytics & EDA dashboard."""
    ensure_app_state()
    inject_custom_css()
    lang = get_lang()

    render_hero_header(f"📊 {t('nav_analytics', lang)}")

    df: pd.DataFrame = st.session_state["dataset"]
    bundle: dict = st.session_state["model_bundle"]

    # Interactive Filters
    st.subheader(f"🔍 {t('filter_data_heading', lang)}")
    f1, f2, f3, f4 = st.columns(4)
    with f1:
        states = sorted(df["State"].unique().tolist())
        sel_states = st.multiselect(t("state_label", lang), options=states, default=[], placeholder="All")
    with f2:
        avail_df = df[df["State"].isin(sel_states)] if sel_states else df
        districts = sorted(avail_df["District"].unique().tolist())
        sel_districts = st.multiselect(t("district_label", lang), options=districts, default=[], placeholder="All")
    with f3:
        crops = sorted(df["Crop"].unique().tolist())
        sel_crops = st.multiselect(t("crop_label", lang), options=crops, default=[], placeholder="All")
    with f4:
        seasons = sorted(df["Season"].unique().tolist())
        sel_seasons = st.multiselect(t("season_label", lang), options=seasons, default=[], placeholder="All")

    filtered = df.copy()
    if sel_states:
        filtered = filtered[filtered["State"].isin(sel_states)]
    if sel_districts:
        filtered = filtered[filtered["District"].isin(sel_districts)]
    if sel_crops:
        filtered = filtered[filtered["Crop"].isin(sel_crops)]
    if sel_seasons:
        filtered = filtered[filtered["Season"].isin(sel_seasons)]

    if filtered.empty:
        st.warning("No records match the selected filter combination. Adjust filters to view charts.")
        return

    # KPI Row
    best_m = bundle.get("best_metrics", {})
    k1, k2, k3, k4, k5 = st.columns(5)
    with k1:
        render_metric_card(t("total_records", lang), f"{len(filtered):,}", f"of {len(df):,} total")
    with k2:
        render_metric_card(t("crop_varieties", lang), str(filtered["Crop"].nunique()), f"{filtered['District'].nunique()} {t('districts_word', lang)}")
    with k3:
        render_metric_card(t("avg_yield", lang), f"{filtered['Yield_Ton_Per_Hectare'].mean():.2f}", t("across_records", lang))
    with k4:
        render_metric_card(t("max_yield", lang), f"{filtered['Yield_Ton_Per_Hectare'].max():.2f}", t("observed_peak", lang))
    with k5:
        render_metric_card(
            "Model R² / RMSE",
            f"{best_m.get('R2', 0):.3f} / {best_m.get('RMSE', 0):.2f}",
            bundle.get("best_model_name", ""),
        )

    st.markdown("---")

    # Row 1: Crop Yield & Production
    r1c1, r1c2 = st.columns(2)
    with r1c1:
        st.plotly_chart(plot_crop_average_yield(filtered, lang=lang), use_container_width=True, theme=None)
    with r1c2:
        st.plotly_chart(plot_crop_production_comparison(filtered, lang=lang), use_container_width=True, theme=None)

    # Row 2: Weather vs Yield
    r2c1, r2c2 = st.columns(2)
    with r2c1:
        st.plotly_chart(plot_rainfall_vs_yield(filtered, lang=lang), use_container_width=True, theme=None)
    with r2c2:
        st.plotly_chart(plot_temperature_vs_yield(filtered, lang=lang), use_container_width=True, theme=None)

    # Row 3: Soil pH & Nutrients
    r3c1, r3c2 = st.columns(2)
    with r3c1:
        st.plotly_chart(plot_soil_ph_distribution(filtered, lang=lang), use_container_width=True, theme=None)
    with r3c2:
        st.plotly_chart(plot_nutrient_distribution(filtered, lang=lang), use_container_width=True, theme=None)

    # Row 4: Soil Type & Crop Distribution
    r4c1, r4c2 = st.columns(2)
    with r4c1:
        st.plotly_chart(plot_soil_type_analysis(filtered, lang=lang), use_container_width=True, theme=None)
    with r4c2:
        st.plotly_chart(plot_crop_distribution(filtered, lang=lang), use_container_width=True, theme=None)

    # Row 5: District-wise Yield & Correlation Heatmap
    r5c1, r5c2 = st.columns(2)
    with r5c1:
        st.plotly_chart(plot_district_yield_analysis(filtered, lang=lang), use_container_width=True, theme=None)
    with r5c2:
        st.plotly_chart(plot_correlation_heatmap(filtered, lang=lang), use_container_width=True, theme=None)

    # Row 6: Model Performance Comparison
    metrics_list = bundle.get("metrics", [])
    if metrics_list:
        st.subheader(f"🤖 {t('model_perf_test_heading', lang)}")
        st.plotly_chart(plot_model_comparison(metrics_list, lang=lang), use_container_width=True, theme=None)


render_page()
