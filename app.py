"""Main entry point and Dashboard page for SMART FARM AI."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.config import (
    DEFAULT_DATASET_PATH,
    DEFAULT_MODEL_PATH,
    REQUIRED_COLUMNS,
    SAMPLE_DATASET_PATH,
    t,
)
from src.data_preprocessing import (
    clean_dataset,
    load_or_create_dataset,
    validate_dataset_columns,
)
from src.prediction import load_prediction_history
from src.train_model import train_and_evaluate_models, validate_dataset_for_training
from src.ui_shared import (
    ensure_app_state,
    get_lang,
    inject_custom_css,
    render_hero_header,
    render_metric_card,
    render_sidebar_status,
)
from src.visualization import (
    plot_crop_average_yield,
    plot_crop_distribution,
    plot_model_comparison,
)

st.set_page_config(
    page_title="SMART FARM AI | Crop Yield Prediction & Smart Farming Advisor",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded",
)


def render_dashboard_page() -> None:
    """Render the main Dashboard with KPIs, dataset upload, model comparison, and overview charts."""
    lang = get_lang()
    render_hero_header()

    df: pd.DataFrame = st.session_state["dataset"]
    bundle: dict = st.session_state["model_bundle"]
    best_metrics = bundle.get("best_metrics", {})

    # Top KPI row
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        ds_sub = t("synthetic_demo", lang) if st.session_state.get("is_synthetic", True) else st.session_state.get("dataset_source_name", "")
        render_metric_card(t("total_records", lang), f"{len(df):,}", ds_sub)
    with c2:
        render_metric_card(t("crop_varieties", lang), str(df["Crop"].nunique()), f"{df['State'].nunique()} {t('states_word', lang)}")
    with c3:
        render_metric_card(t("avg_yield", lang), f"{df['Yield_Ton_Per_Hectare'].mean():.2f}", t("across_records", lang))
    with c4:
        render_metric_card(t("max_yield", lang), f"{df['Yield_Ton_Per_Hectare'].max():.2f}", t("observed_peak", lang))
    with c5:
        render_metric_card(
            t("best_model", lang),
            bundle.get("best_model_name", "N/A").replace(" Regressor", ""),
            f"R² = {best_metrics.get('R2', 0):.3f} | MAE = {best_metrics.get('MAE', 0):.2f}",
        )

    warning_msg = bundle.get("dataset_info", {}).get("warning", "")
    if warning_msg:
        st.warning(warning_msg)

    st.markdown("---")

    # Dataset Management & CSV Upload Section
    with st.expander(f"📂 {t('data_manager_title', lang)}", expanded=False):
        st.write(
            f"{t('upload_csv_help', lang)} "
            f"{t('required_cols_label', lang)} ({len(REQUIRED_COLUMNS)}): `{', '.join(REQUIRED_COLUMNS)}`"
        )
        col_up, col_sample = st.columns([2.2, 1], vertical_alignment="bottom")
        with col_up:
            uploaded_file = st.file_uploader(
                t("upload_csv_label", lang),
                type=["csv"],
                key="dashboard_csv_uploader",
            )
        with col_sample:
            if SAMPLE_DATASET_PATH.exists():
                st.download_button(
                    label=f"⬇️ {t('download_sample_csv', lang)}",
                    data=SAMPLE_DATASET_PATH.read_bytes(),
                    file_name="sample_crop_yield_data.csv",
                    mime="text/csv",
                    use_container_width=True,
                )
            if st.button(f"🔄 {t('reset_demo_btn', lang)}", key="reset_demo_btn", use_container_width=True):
                demo_df, demo_report, is_synth = load_or_create_dataset(DEFAULT_DATASET_PATH)
                new_bundle = train_and_evaluate_models(demo_df, model_path=DEFAULT_MODEL_PATH, is_synthetic=is_synth)
                st.session_state["dataset"] = demo_df
                st.session_state["cleaning_report"] = demo_report
                st.session_state["is_synthetic"] = is_synth
                st.session_state["dataset_source_name"] = "Synthetic Demonstration Dataset"
                st.session_state["model_bundle"] = new_bundle
                st.success("Restored synthetic demonstration dataset and retrained models.")
                st.rerun()

        if uploaded_file is not None:
            try:
                raw_uploaded = pd.read_csv(uploaded_file)
                is_valid, _, msg = validate_dataset_columns(raw_uploaded)
                if not is_valid:
                    st.error(f"CSV Validation Failed: {msg}")
                else:
                    cleaned_df, clean_report = clean_dataset(raw_uploaded)
                    suitable, suit_msg = validate_dataset_for_training(cleaned_df)
                    if not suitable:
                        st.warning(f"Dataset loaded ({len(cleaned_df)} clean rows), but training skipped: {suit_msg}")
                    else:
                        if st.button(f"🚀 {t('retrain_uploaded_btn', lang)}", type="primary"):
                            with st.spinner("Preprocessing dataset and training Random Forest & Gradient Boosting..."):
                                new_bundle = train_and_evaluate_models(
                                    cleaned_df,
                                    model_path=DEFAULT_MODEL_PATH,
                                    is_synthetic=False,
                                )
                            st.session_state["dataset"] = cleaned_df
                            st.session_state["cleaning_report"] = clean_report
                            st.session_state["is_synthetic"] = False
                            st.session_state["dataset_source_name"] = f"Uploaded CSV ({uploaded_file.name})"
                            st.session_state["model_bundle"] = new_bundle
                            st.success(
                                f"Uploaded dataset cleaned ({clean_report['final_rows']} rows) and models retrained! "
                                f"Best model: {new_bundle['best_model_name']}"
                            )
                            st.rerun()
            except Exception as exc:
                st.error(f"Could not process uploaded CSV file: {exc}")

        report = st.session_state.get("cleaning_report", {})
        if report:
            st.caption(
                f"Latest Preprocessing Summary — Initial rows: {report.get('initial_rows', 0)} | "
                f"Final clean rows: {report.get('final_rows', 0)} | "
                f"Duplicates removed: {report.get('duplicates_removed', 0)} | "
                f"Missing values imputed: {report.get('missing_values_imputed', 0)} | "
                f"Outliers capped: {report.get('outliers_capped', 0)}"
            )

    # Model Evaluation & Comparison
    st.subheader(f"🤖 {t('model_eval_heading', lang)}")
    metrics_list = bundle.get("metrics", [])
    m_col1, m_col2 = st.columns([1, 1.3])
    with m_col1:
        metrics_df = pd.DataFrame(metrics_list)
        st.dataframe(metrics_df, use_container_width=True, hide_index=True)
        train_n = bundle.get("dataset_info", {}).get("train_rows", 0)
        test_n = bundle.get("dataset_info", {}).get("test_rows", 0)
        st.info(
            f"**{t('selected_pipeline_label', lang)}:** `{bundle.get('best_model_name')}` "
            f"({t('trained_eval_summary', lang).format(train=train_n, test=test_n)})"
        )
    with m_col2:
        if metrics_list:
            st.plotly_chart(plot_model_comparison(metrics_list, lang=lang), use_container_width=True, theme=None)

    # Quick Overview Visualizations
    st.subheader(f"📊 {t('dataset_overview_heading', lang)}")
    ov1, ov2 = st.columns(2)
    with ov1:
        st.plotly_chart(plot_crop_average_yield(df, lang=lang), use_container_width=True, theme=None)
    with ov2:
        st.plotly_chart(plot_crop_distribution(df, lang=lang), use_container_width=True, theme=None)

    # Optional SQLite Prediction History
    history_df = load_prediction_history(limit=10)
    if not history_df.empty:
        st.subheader(f"🕒 {t('recent_predictions_heading', lang)}")
        st.dataframe(history_df, use_container_width=True, hide_index=True)


def main() -> None:
    """Configure global app state, language toggle, and multipage navigation."""
    ensure_app_state()
    inject_custom_css()

    lang_choice = st.sidebar.radio(
        t("language_label", get_lang()),
        options=["English", "தமிழ் (Tamil)"],
        index=0 if get_lang() == "en" else 1,
        horizontal=True,
    )
    st.session_state["lang"] = "en" if lang_choice == "English" else "ta"
    lang = get_lang()

    pages = [
        st.Page(render_dashboard_page, title=t("nav_dashboard", lang), icon="🏠", default=True),
        st.Page("pages/1_Crop_Prediction.py", title=t("nav_prediction", lang), icon="🌾"),
        st.Page("pages/2_Crop_Recommendation.py", title=t("nav_recommendation", lang), icon="🌱"),
        st.Page("pages/3_Smart_Farming_Advisor.py", title=t("nav_advisor", lang), icon="🧠"),
        st.Page("pages/4_Analytics_Dashboard.py", title=t("nav_analytics", lang), icon="📊"),
        st.Page("pages/5_About_Project.py", title=t("nav_about", lang), icon="ℹ️"),
    ]

    nav = st.navigation(pages)
    render_sidebar_status()
    nav.run()


if __name__ == "__main__":
    main()
