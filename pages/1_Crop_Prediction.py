"""Page 1: Interactive Crop Yield Prediction and PDF Report Generation."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.config import (
    CROPS,
    FERTILIZER_TYPES,
    IRRIGATION_TYPES,
    MONTHS,
    NUMERIC_BOUNDS,
    SEASONS,
    SOIL_TYPES,
    STATE_DISTRICTS,
    t,
)
from src.prediction import predict_crop_yield, save_prediction_to_db
from src.recommendations import (
    analyze_fertilizer_and_soil,
    analyze_irrigation,
    analyze_sowing_window,
    analyze_weather_risks,
    recommend_crops,
)
from src.report_generator import generate_farming_report_pdf
from src.ui_shared import (
    ensure_app_state,
    get_lang,
    inject_custom_css,
    render_hero_header,
    render_metric_card,
)


def render_page() -> None:
    """Render the interactive crop yield prediction form and results."""
    ensure_app_state()
    inject_custom_css()
    lang = get_lang()

    render_hero_header(f"🌾 {t('nav_prediction', lang)}")

    df: pd.DataFrame = st.session_state["dataset"]
    bundle: dict = st.session_state["model_bundle"]
    cat_opts = bundle.get("category_options", {})
    raw_map = bundle.get("state_district_map", {})
    state_dist_map = {
        st_name: sorted(set(STATE_DISTRICTS.get(st_name, [])) | set(raw_map.get(st_name, [])))
        for st_name in sorted(set(STATE_DISTRICTS.keys()) | set(raw_map.keys()))
    }

    states = sorted(state_dist_map.keys()) if state_dist_map else sorted(STATE_DISTRICTS.keys())
    crops = cat_opts.get("Crop", CROPS)
    seasons = cat_opts.get("Season", SEASONS)
    soil_types = cat_opts.get("Soil_Type", SOIL_TYPES)
    irrigations = cat_opts.get("Irrigation", IRRIGATION_TYPES)
    fertilizers = cat_opts.get("Fertilizer_Used", FERTILIZER_TYPES)
    months = MONTHS

    st.subheader(f"📝 {t('enter_field_details', lang)}")

    # Location & Crop Selection (kept reactive so District filters dynamically by State)
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        selected_state = st.selectbox(t("state_label", lang), options=states, index=0, key="pred_state")
    with col2:
        district_options = state_dist_map.get(selected_state, ["Central District"])
        selected_district = st.selectbox(t("district_label", lang), options=district_options, index=0, key="pred_district")
    with col3:
        selected_crop = st.selectbox(t("crop_label", lang), options=crops, index=0, key="pred_crop")
    with col4:
        selected_season = st.selectbox(t("season_label", lang), options=seasons, index=0, key="pred_season")

    col5, col6, col7, col8 = st.columns(4)
    with col5:
        selected_soil = st.selectbox(t("soil_type_label", lang), options=soil_types, index=0, key="pred_soil")
    with col6:
        selected_irrigation = st.selectbox(t("irrigation_label", lang), options=irrigations, index=0, key="pred_irrigation")
    with col7:
        selected_fertilizer = st.selectbox(t("fertilizer_label", lang), options=fertilizers, index=0, key="pred_fertilizer")
    with col8:
        selected_month = st.selectbox(t("sowing_month_label", lang), options=months, index=5, key="pred_month")

    st.markdown(f"##### 🌱 {t('soil_weather_params', lang)}")
    n1, n2, n3, n4 = st.columns(4)
    with n1:
        soil_ph = st.number_input(
            t("soil_ph_label", lang),
            min_value=float(NUMERIC_BOUNDS["Soil_pH"][0]),
            max_value=float(NUMERIC_BOUNDS["Soil_pH"][1]),
            value=6.5,
            step=0.1,
            key="pred_ph",
        )
        rainfall_mm = st.number_input(
            t("rainfall_label", lang),
            min_value=float(NUMERIC_BOUNDS["Rainfall_mm"][0]),
            max_value=float(NUMERIC_BOUNDS["Rainfall_mm"][1]),
            value=950.0,
            step=25.0,
            key="pred_rain",
        )
    with n2:
        nitrogen = st.number_input(
            t("nitrogen_label", lang),
            min_value=float(NUMERIC_BOUNDS["Nitrogen"][0]),
            max_value=float(NUMERIC_BOUNDS["Nitrogen"][1]),
            value=95.0,
            step=5.0,
            key="pred_n",
        )
        temperature_c = st.number_input(
            t("temperature_label", lang),
            min_value=float(NUMERIC_BOUNDS["Temperature_C"][0]),
            max_value=float(NUMERIC_BOUNDS["Temperature_C"][1]),
            value=26.5,
            step=0.5,
            key="pred_temp",
        )
    with n3:
        phosphorus = st.number_input(
            t("phosphorus_label", lang),
            min_value=float(NUMERIC_BOUNDS["Phosphorus"][0]),
            max_value=float(NUMERIC_BOUNDS["Phosphorus"][1]),
            value=45.0,
            step=2.0,
            key="pred_p",
        )
        humidity = st.number_input(
            t("humidity_label", lang),
            min_value=float(NUMERIC_BOUNDS["Humidity"][0]),
            max_value=float(NUMERIC_BOUNDS["Humidity"][1]),
            value=70.0,
            step=1.0,
            key="pred_hum",
        )
    with n4:
        potassium = st.number_input(
            t("potassium_label", lang),
            min_value=float(NUMERIC_BOUNDS["Potassium"][0]),
            max_value=float(NUMERIC_BOUNDS["Potassium"][1]),
            value=45.0,
            step=2.0,
            key="pred_k",
        )
        area_hectares = st.number_input(
            t("area_label", lang),
            min_value=float(NUMERIC_BOUNDS["Area_Hectares"][0]),
            max_value=float(NUMERIC_BOUNDS["Area_Hectares"][1]),
            value=2.5,
            step=0.5,
            key="pred_area",
        )

    predict_clicked = st.button(t("predict_btn", lang), type="primary", use_container_width=True)

    if predict_clicked:
        payload = {
            "State": selected_state,
            "District": selected_district,
            "Crop": selected_crop,
            "Season": selected_season,
            "Soil_Type": selected_soil,
            "Soil_pH": soil_ph,
            "Nitrogen": nitrogen,
            "Phosphorus": phosphorus,
            "Potassium": potassium,
            "Rainfall_mm": rainfall_mm,
            "Temperature_C": temperature_c,
            "Humidity": humidity,
            "Area_Hectares": area_hectares,
            "Irrigation": selected_irrigation,
            "Fertilizer_Used": selected_fertilizer,
            "Sowing_Month": selected_month,
        }
        try:
            result = predict_crop_yield(payload, bundle=bundle)
            st.session_state["latest_prediction"] = result
            save_prediction_to_db(result)
            st.success("Prediction completed successfully!")
        except ValueError as ve:
            st.error(f"Input Validation Error: {ve}")
        except Exception as exc:
            st.error(f"Prediction Failed: {exc}")

    latest = st.session_state.get("latest_prediction")
    if latest:
        st.markdown("---")
        st.subheader(f"📈 {t('prediction_results', lang)}")
        r1, r2, r3, r4, r5 = st.columns(5)
        with r1:
            render_metric_card(
                t("predicted_yield", lang),
                f"{latest['predicted_yield_t_ha']:.2f} t/ha",
                t("per_ha_est", lang),
            )
        with r2:
            render_metric_card(
                t("total_production", lang),
                f"{latest['total_production_tonnes']:.2f} t",
                f"Yield × {latest['area_hectares']:.2f} ha",
            )
        with r3:
            render_metric_card(t("selected_crop", lang), latest["crop"], latest["inputs"]["Season"])
        with r4:
            render_metric_card(t("selected_district", lang), latest["district"], latest["state"])
        with r5:
            render_metric_card(
                t("model_used", lang),
                latest["model_name"].replace(" Regressor", ""),
                latest["timestamp"],
            )

        st.info(t("estimate_disclaimer", lang))

        # Build advisory context so the PDF Report works directly from this page as well
        inp = latest["inputs"]
        fert_info = analyze_fertilizer_and_soil(
            inp["Nitrogen"], inp["Phosphorus"], inp["Potassium"], inp["Soil_pH"], inp["Crop"]
        )
        irr_info = analyze_irrigation(inp["Rainfall_mm"], inp["Irrigation"], inp["Crop"])
        sow_info = analyze_sowing_window(inp["Crop"], inp["Sowing_Month"], inp["Season"])
        weather_alerts = analyze_weather_risks(inp["Rainfall_mm"], inp["Temperature_C"], inp["Humidity"], inp["Crop"])
        recs = recommend_crops(
            inp["Soil_Type"],
            inp["Soil_pH"],
            inp["Nitrogen"],
            inp["Phosphorus"],
            inp["Potassium"],
            inp["Rainfall_mm"],
            inp["Temperature_C"],
            inp["Humidity"],
            df=df,
            top_n=3,
        )

        pdf_bytes = generate_farming_report_pdf(
            prediction_result=latest,
            fertilizer_analysis=fert_info,
            irrigation_analysis=irr_info,
            sowing_analysis=sow_info,
            weather_alerts=weather_alerts,
            crop_recommendations=recs,
        )
        st.download_button(
            label=f"📄 {t('download_pdf', lang)}",
            data=pdf_bytes,
            file_name=f"smart_farm_report_{latest['crop'].lower()}_{latest['district'].lower().replace(' ', '_')}.pdf",
            mime="application/pdf",
            use_container_width=True,
        )


render_page()
