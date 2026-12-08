"""Page 3: Smart Farming Advisor, What-If Simulator, and PDF Report Export."""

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
from src.prediction import predict_crop_yield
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
from src.visualization import plot_what_if_comparison


def render_page() -> None:
    """Render Fertilizer, Irrigation, Sowing, Weather Alerts, What-If Simulator, and PDF export."""
    ensure_app_state()
    inject_custom_css()
    lang = get_lang()

    render_hero_header(f"🧠 {t('nav_advisor', lang)}")
    st.info(t("advisor_disclaimer", lang))

    df: pd.DataFrame = st.session_state["dataset"]
    bundle: dict = st.session_state["model_bundle"]
    latest = st.session_state.get("latest_prediction")

    # Seed defaults from latest prediction if available
    base_inputs = (latest or {}).get(
        "inputs",
        {
            "State": sorted(STATE_DISTRICTS.keys())[0],
            "District": STATE_DISTRICTS[sorted(STATE_DISTRICTS.keys())[0]][0],
            "Crop": CROPS[0],
            "Season": SEASONS[0],
            "Soil_Type": SOIL_TYPES[0],
            "Soil_pH": 6.4,
            "Nitrogen": 85.0,
            "Phosphorus": 42.0,
            "Potassium": 40.0,
            "Rainfall_mm": 900.0,
            "Temperature_C": 27.0,
            "Humidity": 72.0,
            "Area_Hectares": 2.5,
            "Irrigation": IRRIGATION_TYPES[0],
            "Fertilizer_Used": FERTILIZER_TYPES[0],
            "Sowing_Month": "June",
        },
    )

    def _idx(options: list[str], val: str, fallback: int = 0) -> int:
        return options.index(val) if val in options else fallback

    crop_opts = bundle["category_options"].get("Crop", CROPS)
    soil_opts = bundle["category_options"].get("Soil_Type", SOIL_TYPES)
    season_opts = bundle["category_options"].get("Season", SEASONS)
    state_opts = sorted(bundle.get("state_district_map", STATE_DISTRICTS).keys())
    irr_opts = bundle["category_options"].get("Irrigation", IRRIGATION_TYPES)
    fert_opts = bundle["category_options"].get("Fertilizer_Used", FERTILIZER_TYPES)

    with st.expander(f"⚙️ {t('active_field_params', lang)}", expanded=latest is None):
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            crop = st.selectbox("Crop", options=crop_opts, index=_idx(crop_opts, str(base_inputs["Crop"])))
            soil_type = st.selectbox("Soil Type", options=soil_opts, index=_idx(soil_opts, str(base_inputs["Soil_Type"])))
            soil_ph = st.number_input("Soil pH", 3.5, 9.5, float(base_inputs["Soil_pH"]), 0.1)
        with c2:
            season = st.selectbox("Season", options=season_opts, index=_idx(season_opts, str(base_inputs["Season"])))
            sowing_month = st.selectbox(
                "Sowing Month",
                options=MONTHS,
                index=_idx(MONTHS, str(base_inputs["Sowing_Month"]), fallback=5),
            )
            area_ha = st.number_input("Area (hectares)", 0.1, 10000.0, float(base_inputs["Area_Hectares"]), 0.5)
        with c3:
            nitrogen = st.number_input("Nitrogen (kg/ha)", 0.0, 300.0, float(base_inputs["Nitrogen"]), 5.0)
            phosphorus = st.number_input("Phosphorus (kg/ha)", 0.0, 200.0, float(base_inputs["Phosphorus"]), 2.0)
            potassium = st.number_input("Potassium (kg/ha)", 0.0, 300.0, float(base_inputs["Potassium"]), 2.0)
        with c4:
            rainfall = st.number_input("Rainfall (mm)", 0.0, 4000.0, float(base_inputs["Rainfall_mm"]), 25.0)
            temperature = st.number_input("Temperature (°C)", -5.0, 52.0, float(base_inputs["Temperature_C"]), 0.5)
            humidity = st.number_input("Humidity (%)", 5.0, 100.0, float(base_inputs["Humidity"]), 1.0)

        i1, i2, i3, i4 = st.columns(4)
        with i1:
            state = st.selectbox("State", options=state_opts, index=_idx(state_opts, str(base_inputs["State"])))
        with i2:
            districts = bundle.get("state_district_map", STATE_DISTRICTS).get(state, [base_inputs["District"]])
            district = st.selectbox("District", options=districts, index=_idx(districts, str(base_inputs["District"])))
        with i3:
            irrigation = st.selectbox(
                "Irrigation Type",
                options=irr_opts,
                index=_idx(irr_opts, str(base_inputs["Irrigation"])),
            )
        with i4:
            fertilizer = st.selectbox(
                "Fertilizer Used",
                options=fert_opts,
                index=_idx(fert_opts, str(base_inputs["Fertilizer_Used"])),
            )

    current_payload = {
        "State": state,
        "District": district,
        "Crop": crop,
        "Season": season,
        "Soil_Type": soil_type,
        "Soil_pH": soil_ph,
        "Nitrogen": nitrogen,
        "Phosphorus": phosphorus,
        "Potassium": potassium,
        "Rainfall_mm": rainfall,
        "Temperature_C": temperature,
        "Humidity": humidity,
        "Area_Hectares": area_ha,
        "Irrigation": irrigation,
        "Fertilizer_Used": fertilizer,
        "Sowing_Month": sowing_month,
    }

    # Compute baseline prediction for current parameters
    baseline_result = predict_crop_yield(current_payload, bundle=bundle)

    # A. Fertilizer, B. Irrigation, C. Sowing, D. Weather Alerts
    fert_analysis = analyze_fertilizer_and_soil(nitrogen, phosphorus, potassium, soil_ph, crop)
    irr_analysis = analyze_irrigation(rainfall, irrigation, crop)
    sow_analysis = analyze_sowing_window(crop, sowing_month, season)
    weather_alerts = analyze_weather_risks(rainfall, temperature, humidity, crop)
    recs = recommend_crops(soil_type, soil_ph, nitrogen, phosphorus, potassium, rainfall, temperature, humidity, df=df, top_n=3)

    tab_fert, tab_irr, tab_sow, tab_weather = st.tabs(
        [
            f"🧪 {t('tab_fertilizer', lang)}",
            f"💧 {t('tab_irrigation', lang)}",
            f"📅 {t('tab_sowing', lang)}",
            f"🌦️ {t('tab_weather', lang)}",
        ]
    )

    with tab_fert:
        st.subheader("Soil Nutrient & Fertilizer Analysis")
        s1, s2, s3, s4 = st.columns(4)
        statuses = fert_analysis["statuses"]
        with s1:
            render_metric_card("Nitrogen Status", statuses["Nitrogen"], f"{nitrogen:.1f} kg/ha")
        with s2:
            render_metric_card("Phosphorus Status", statuses["Phosphorus"], f"{phosphorus:.1f} kg/ha")
        with s3:
            render_metric_card("Potassium Status", statuses["Potassium"], f"{potassium:.1f} kg/ha")
        with s4:
            render_metric_card("Soil pH Status", statuses["Soil_pH"], f"pH {soil_ph:.2f}")

        if fert_analysis["low_nutrients"]:
            st.warning(f"Low Nutrient(s) Identified: {', '.join(fert_analysis['low_nutrients'])}")
        for tip in fert_analysis["guidance"]:
            st.write(f"• {tip}")

    with tab_irr:
        st.subheader(f"Water Management Guidance ({irr_analysis['status']})")
        st.caption(f"Crop Water Demand Class: {irr_analysis['water_demand']} | Selected Method: {irrigation}")
        for sug in irr_analysis["suggestions"]:
            st.write(f"• {sug}")

    with tab_sow:
        st.subheader(f"Sowing Window Check: {sow_analysis['status']}")
        if sow_analysis["status"] == "Optimal Sowing Window":
            st.success(sow_analysis["message"])
        else:
            st.warning(sow_analysis["message"])

    with tab_weather:
        st.subheader("Weather & Climate Risk Alerts")
        for alert in weather_alerts:
            sev = alert["severity"]
            msg = f"**{alert['title']}**: {alert['detail']}"
            if sev == "High":
                st.error(msg)
            elif sev == "Medium":
                st.warning(msg)
            else:
                st.success(msg)

    # E. What-If Simulator
    st.markdown("---")
    st.subheader(f"🔬 {t('what_if_heading', lang)}")
    st.caption(t("what_if_caption", lang))

    w1, w2, w3, w4 = st.columns(4)
    with w1:
        sim_rain = st.slider(
            "Simulated Rainfall (mm)",
            min_value=float(NUMERIC_BOUNDS["Rainfall_mm"][0]),
            max_value=2800.0,
            value=float(min(rainfall, 2800.0)),
            step=25.0,
        )
    with w2:
        sim_n = st.slider("Simulated Nitrogen (kg/ha)", 0.0, 260.0, float(min(nitrogen, 260.0)), 5.0)
        sim_p = st.slider("Simulated Phosphorus (kg/ha)", 0.0, 150.0, float(min(phosphorus, 150.0)), 2.0)
    with w3:
        sim_k = st.slider("Simulated Potassium (kg/ha)", 0.0, 220.0, float(min(potassium, 220.0)), 2.0)
        sim_fert = st.selectbox(
            "Simulated Fertilizer",
            options=bundle["category_options"].get("Fertilizer_Used", FERTILIZER_TYPES),
            index=0,
            key="sim_fert",
        )
    with w4:
        sim_irr = st.selectbox(
            "Simulated Irrigation",
            options=bundle["category_options"].get("Irrigation", IRRIGATION_TYPES),
            index=0,
            key="sim_irr",
        )
        sim_month = st.selectbox(
            "Simulated Sowing Month",
            options=MONTHS,
            index=MONTHS.index(sowing_month) if sowing_month in MONTHS else 5,
            key="sim_month",
        )

    sim_payload = {
        **current_payload,
        "Rainfall_mm": sim_rain,
        "Nitrogen": sim_n,
        "Phosphorus": sim_p,
        "Potassium": sim_k,
        "Fertilizer_Used": sim_fert,
        "Irrigation": sim_irr,
        "Sowing_Month": sim_month,
    }
    sim_result = predict_crop_yield(sim_payload, bundle=bundle)

    base_y = baseline_result["predicted_yield_t_ha"]
    sim_y = sim_result["predicted_yield_t_ha"]
    delta_y = round(sim_y - base_y, 2)
    pct_change = ((sim_y - base_y) / base_y * 100.0) if base_y > 0 else 0.0

    sc1, sc2, sc3 = st.columns(3)
    with sc1:
        render_metric_card(t("baseline_est", lang), f"{base_y:.2f} t/ha", f"Total: {baseline_result['total_production_tonnes']:.2f} t")
    with sc2:
        render_metric_card(t("simulated_est", lang), f"{sim_y:.2f} t/ha", f"Total: {sim_result['total_production_tonnes']:.2f} t")
    with sc3:
        sign = "+" if delta_y >= 0 else ""
        render_metric_card(t("est_difference", lang), f"{sign}{delta_y:.2f} t/ha", f"{sign}{pct_change:.1f}%")

    st.plotly_chart(plot_what_if_comparison(base_y, sim_y, area_ha, lang=lang), use_container_width=True, theme=None)

    # PDF Report Download
    st.markdown("---")
    st.subheader(f"📄 {t('export_pdf_heading', lang)}")
    pdf_bytes = generate_farming_report_pdf(
        prediction_result=baseline_result,
        fertilizer_analysis=fert_analysis,
        irrigation_analysis=irr_analysis,
        sowing_analysis=sow_analysis,
        weather_alerts=weather_alerts,
        crop_recommendations=recs,
    )
    st.download_button(
        label=f"⬇️ {t('download_pdf', lang)}",
        data=pdf_bytes,
        file_name=f"smart_farm_advisory_{crop.lower()}.pdf",
        mime="application/pdf",
        type="primary",
        use_container_width=True,
    )


render_page()
