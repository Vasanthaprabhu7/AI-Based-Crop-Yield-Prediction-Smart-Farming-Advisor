"""Shared Streamlit UI styling, session state management, and reusable components."""

from __future__ import annotations

from typing import Any

import pandas as pd
import streamlit as st

from src.config import DEFAULT_DATASET_PATH, DEFAULT_MODEL_PATH, t
from src.data_preprocessing import load_or_create_dataset
from src.prediction import load_model_bundle
from src.train_model import train_and_evaluate_models


def inject_custom_css() -> None:
    """Apply the green-and-white SMART FARM AI dashboard styling."""
    st.markdown(
        """
        <style>
        /* Main page background and typography */
        .stApp {
            background-color: #F6FBF7;
            color: #1B2A22;
        }
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #14452F 0%, #1B5E20 100%);
            color: #FFFFFF;
        }
        [data-testid="stSidebar"] * {
            color: #F0FDF4 !important;
        }
        [data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] *,
        [data-testid="stSidebar"] .stRadio label {
            color: #FFFFFF !important;
        }
        /* Expander & file uploader contrast fixes */
        [data-testid="stExpander"] {
            background-color: #FFFFFF !important;
            border: 1px solid #C8E6C9 !important;
            border-radius: 12px !important;
        }
        [data-testid="stExpander"] summary,
        [data-testid="stExpander"] summary * {
            color: #14452F !important;
            font-weight: 600 !important;
        }
        [data-testid="stFileUploaderDropzone"] {
            background-color: #F8FBF9 !important;
            border: 1.5px dashed #81C784 !important;
            border-radius: 10px !important;
            color: #1B2A22 !important;
        }
        [data-testid="stFileUploaderDropzone"] * {
            color: #1B2A22 !important;
        }
        [data-testid="stFileUploaderDropzone"] button {
            background-color: #E8F5E9 !important;
            color: #1B5E20 !important;
            border: 1px solid #2E7D32 !important;
            font-weight: 600 !important;
        }
        /* Hero banner */
        .sf-hero {
            background: linear-gradient(135deg, #1B5E20 0%, #2E7D32 60%, #43A047 100%);
            color: #FFFFFF;
            padding: 1.4rem 1.8rem;
            border-radius: 14px;
            box-shadow: 0 6px 20px rgba(27, 94, 32, 0.16);
            margin-bottom: 1.1rem;
        }
        .sf-badge {
            display: inline-block;
            background-color: rgba(255, 255, 255, 0.18);
            border: 1px solid rgba(255, 255, 255, 0.35);
            padding: 0.2rem 0.7rem;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.06em;
            margin-bottom: 0.45rem;
        }
        .sf-hero h1 {
            margin: 0.1rem 0 0.35rem 0;
            font-size: 1.75rem;
            font-weight: 700;
            color: #FFFFFF;
        }
        .sf-hero p {
            margin: 0;
            font-size: 0.98rem;
            color: #E8F5E9;
        }
        /* Metric / KPI cards */
        .sf-card {
            background-color: #FFFFFF;
            border: 1px solid #D8EAD9;
            border-left: 5px solid #2E7D32;
            border-radius: 12px;
            padding: 1rem 1.15rem;
            box-shadow: 0 2px 8px rgba(16, 24, 40, 0.04);
            margin-bottom: 0.8rem;
        }
        .sf-card-label {
            font-size: 0.82rem;
            color: #4B6356;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.03em;
            margin-bottom: 0.25rem;
        }
        .sf-card-value {
            font-size: 1.45rem;
            font-weight: 700;
            color: #14452F;
            line-height: 1.2;
        }
        .sf-card-sub {
            font-size: 0.8rem;
            color: #5C7265;
            margin-top: 0.25rem;
        }
        /* Consistent high-contrast buttons & alignment */
        .stButton > button,
        .stFormSubmitButton > button,
        .stDownloadButton > button {
            min-height: 2.75rem !important;
            border-radius: 8px !important;
            font-weight: 600 !important;
            padding: 0.5rem 1.1rem !important;
            transition: all 0.15s ease-in-out !important;
        }
        .stButton > button[kind="primary"],
        .stFormSubmitButton > button {
            background-color: #1B5E20 !important;
            color: #FFFFFF !important;
            border: 1px solid #1B5E20 !important;
        }
        .stButton > button[kind="primary"]:hover,
        .stFormSubmitButton > button:hover {
            background-color: #2E7D32 !important;
            border-color: #2E7D32 !important;
        }
        .stButton > button[kind="secondary"] {
            background-color: #FFFFFF !important;
            color: #1B5E20 !important;
            border: 1.5px solid #2E7D32 !important;
        }
        .stButton > button[kind="secondary"]:hover {
            background-color: #E8F5E9 !important;
            color: #14452F !important;
        }
        .stDownloadButton > button {
            background-color: #00695C !important;
            color: #FFFFFF !important;
            border: 1px solid #00695C !important;
        }
        .stDownloadButton > button:hover {
            background-color: #004D40 !important;
            border-color: #004D40 !important;
        }
        .stButton > button *,
        .stDownloadButton > button *,
        .stFormSubmitButton > button * {
            color: inherit !important;
        }
        /* Inline code contrast inside light theme */
        code {
            background-color: #EAF4EC !important;
            color: #14452F !important;
            padding: 0.15rem 0.35rem !important;
            border-radius: 5px !important;
        }
        /* Advisory cards */
        .sf-section-box {
            background-color: #FFFFFF;
            border: 1px solid #DCECE0;
            border-radius: 12px;
            padding: 1.1rem 1.25rem;
            margin-bottom: 1rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def ensure_app_state() -> None:
    """Initialize dataset, model bundle, and language preference in session state."""
    if "lang" not in st.session_state:
        st.session_state["lang"] = "en"

    if "dataset" not in st.session_state:
        df, report, is_synthetic = load_or_create_dataset(DEFAULT_DATASET_PATH)
        st.session_state["dataset"] = df
        st.session_state["cleaning_report"] = report
        st.session_state["is_synthetic"] = is_synthetic
        st.session_state["dataset_source_name"] = (
            "Synthetic Demonstration Dataset (crop_yield_dataset.csv)" if is_synthetic else "Loaded Dataset"
        )

    if "model_bundle" not in st.session_state:
        try:
            st.session_state["model_bundle"] = load_model_bundle(DEFAULT_MODEL_PATH)
        except Exception:
            # Train automatically on first launch if model file is missing
            df = st.session_state["dataset"]
            bundle = train_and_evaluate_models(
                df,
                model_path=DEFAULT_MODEL_PATH,
                is_synthetic=st.session_state.get("is_synthetic", True),
            )
            st.session_state["model_bundle"] = bundle


def get_lang() -> str:
    """Return active UI language code ('en' or 'ta')."""
    return st.session_state.get("lang", "en")


def render_metric_card(label: str, value: str, subtext: str = "") -> None:
    """Render a styled green-and-white KPI card."""
    sub_html = f'<div class="sf-card-sub">{subtext}</div>' if subtext else ""
    st.markdown(
        f"""
        <div class="sf-card">
            <div class="sf-card-label">{label}</div>
            <div class="sf-card-value">{value}</div>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_hero_header(section_subtitle: str | None = None) -> None:
    """Render the SMART FARM AI header and synthetic dataset notice when applicable."""
    lang = get_lang()
    sub = section_subtitle or t("subtitle", lang)
    st.markdown(
        f"""
        <div class="sf-hero">
            <div class="sf-badge">🌱 {t("app_name", lang)}</div>
            <h1>{t("dashboard_heading", lang)}</h1>
            <p>{sub}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.session_state.get("is_synthetic", True):
        st.warning(t("synthetic_notice", lang))


def render_sidebar_status() -> None:
    """Render active dataset and model summary in the sidebar."""
    lang = get_lang()
    df: pd.DataFrame = st.session_state["dataset"]
    bundle: dict[str, Any] = st.session_state["model_bundle"]
    best = bundle.get("best_metrics", {})

    st.sidebar.markdown("---")
    st.sidebar.markdown(f"### {t('system_status', lang)}")
    source_label = t("synthetic_demo", lang) if st.session_state.get("is_synthetic", True) else t("uploaded_csv", lang)
    st.sidebar.markdown(f"**{t('dataset_label', lang)}:** {source_label} ({len(df):,} {t('rows_word', lang)})")
    st.sidebar.markdown(f"**{t('best_model_sidebar', lang)}:** {bundle.get('best_model_name', 'N/A')}")
    if best:
        st.sidebar.markdown(f"**Test R²:** {best.get('R2', 0):.3f} | **RMSE:** {best.get('RMSE', 0):.3f}")
