"""Application configuration, schema definitions, validation bounds, and UI localization."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"

DEFAULT_DATASET_PATH = DATA_DIR / "crop_yield_dataset.csv"
SAMPLE_DATASET_PATH = DATA_DIR / "sample_data.csv"
DEFAULT_MODEL_PATH = MODELS_DIR / "crop_yield_model.pkl"
HISTORY_DB_PATH = DATA_DIR / "predictions_history.db"

REQUIRED_COLUMNS = [
    "State",
    "District",
    "Crop",
    "Season",
    "Soil_Type",
    "Soil_pH",
    "Nitrogen",
    "Phosphorus",
    "Potassium",
    "Rainfall_mm",
    "Temperature_C",
    "Humidity",
    "Area_Hectares",
    "Irrigation",
    "Fertilizer_Used",
    "Sowing_Month",
    "Yield_Ton_Per_Hectare",
]

CATEGORICAL_COLUMNS = [
    "State",
    "District",
    "Crop",
    "Season",
    "Soil_Type",
    "Irrigation",
    "Fertilizer_Used",
    "Sowing_Month",
]

NUMERIC_COLUMNS = [
    "Soil_pH",
    "Nitrogen",
    "Phosphorus",
    "Potassium",
    "Rainfall_mm",
    "Temperature_C",
    "Humidity",
    "Area_Hectares",
]

TARGET_COLUMN = "Yield_Ton_Per_Hectare"

NUMERIC_BOUNDS = {
    "Soil_pH": (3.5, 9.5),
    "Nitrogen": (0.0, 300.0),
    "Phosphorus": (0.0, 200.0),
    "Potassium": (0.0, 300.0),
    "Rainfall_mm": (0.0, 4000.0),
    "Temperature_C": (-5.0, 52.0),
    "Humidity": (5.0, 100.0),
    "Area_Hectares": (0.1, 10000.0),
    "Yield_Ton_Per_Hectare": (0.05, 160.0),
}

STATE_DISTRICTS = {
    "Tamil Nadu": [
        "Ariyalur", "Chengalpattu", "Chennai", "Coimbatore", "Cuddalore", "Dharmapuri",
        "Dindigul", "Erode", "Kallakurichi", "Kancheepuram", "Kanniyakumari", "Karur",
        "Krishnagiri", "Madurai", "Mayiladuthurai", "Nagapattinam", "Namakkal", "Nilgiris",
        "Perambalur", "Pudukkottai", "Ramanathapuram", "Ranipet", "Salem", "Sivaganga",
        "Tenkasi", "Thanjavur", "Theni", "Thoothukudi", "Tiruchirappalli", "Tirunelveli",
        "Tirupathur", "Tiruppur", "Tiruvallur", "Tiruvannamalai", "Tiruvarur", "Vellore",
        "Viluppuram", "Virudhunagar",
    ],
    "Punjab": ["Amritsar", "Barnala", "Bathinda", "Faridkot", "Ferozepur", "Gurdaspur", "Hoshiarpur", "Jalandhar", "Ludhiana", "Mansa", "Moga", "Patiala", "Sangrur"],
    "Maharashtra": ["Ahmednagar", "Akola", "Amravati", "Aurangabad", "Jalgaon", "Kolhapur", "Latur", "Nagpur", "Nanded", "Nashik", "Pune", "Sangli", "Satara", "Solapur"],
    "Karnataka": ["Bagalkot", "Ballari", "Belagavi", "Bengaluru Rural", "Bidar", "Davanagere", "Dharwad", "Hassan", "Kalaburagi", "Kolar", "Mandya", "Mysuru", "Raichur", "Shivamogga", "Tumakuru"],
    "Andhra Pradesh": ["Anantapur", "Chittoor", "East Godavari", "Guntur", "Kadapa", "Kakinada", "Krishna", "Kurnool", "Nellore", "Prakasam", "Srikakulam", "Tirupati", "Visakhapatnam", "West Godavari"],
    "Uttar Pradesh": ["Agra", "Aligarh", "Ayodhya", "Bareilly", "Gorakhpur", "Jhansi", "Kanpur", "Lucknow", "Mathura", "Meerut", "Moradabad", "Prayagraj", "Saharanpur", "Varanasi"],
    "Kerala": ["Alappuzha", "Ernakulam", "Idukki", "Kannur", "Kasaragod", "Kollam", "Kottayam", "Kozhikode", "Malappuram", "Palakkad", "Pathanamthitta", "Thiruvananthapuram", "Thrissur", "Wayanad"],
    "Telangana": ["Adilabad", "Karimnagar", "Khammam", "Mahabubnagar", "Medak", "Nalgonda", "Nizamabad", "Rangareddy", "Siddipet", "Warangal"],
    "Madhya Pradesh": ["Bhopal", "Gwalior", "Indore", "Jabalpur", "Rewa", "Sagar", "Satna", "Ujjain"],
    "West Bengal": ["Bankura", "Birbhum", "Hooghly", "Howrah", "Jalpaiguri", "Malda", "Murshidabad", "Nadia", "Purba Bardhaman", "Purba Medinipur"],
}

CROPS = ["Rice", "Wheat", "Maize", "Sugarcane", "Cotton", "Groundnut", "Soybean", "Millet"]
SEASONS = ["Kharif", "Rabi", "Zaid", "Whole Year"]
SOIL_TYPES = ["Alluvial", "Black", "Red", "Loamy", "Sandy", "Clay"]
IRRIGATION_TYPES = ["Drip", "Sprinkler", "Canal", "Tube Well", "Rainfed"]
FERTILIZER_TYPES = ["NPK Balanced", "Urea Rich", "DAP + Potash", "Organic", "Minimal"]
MONTHS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]

# English and Tamil translations for navigation, headings, widgets, and chart titles
TRANSLATIONS = {
    "en": {
        "app_name": "SMART FARM AI",
        "dashboard_heading": "AI-Based Crop Yield Prediction & Smart Farming Advisor",
        "subtitle": "Empowering Farmers with Artificial Intelligence and Data-Driven Agricultural Insights",
        "language_label": "Language / மொழி",
        "nav_dashboard": "Dashboard",
        "nav_prediction": "Crop Yield Prediction",
        "nav_recommendation": "Crop Recommendation",
        "nav_advisor": "Smart Farming Advisor",
        "nav_analytics": "Analytics",
        "nav_about": "About Project",
        "system_status": "System Status",
        "dataset_label": "Dataset",
        "synthetic_demo": "Synthetic Demo",
        "uploaded_csv": "Uploaded CSV",
        "rows_word": "rows",
        "best_model_sidebar": "Best Model",
        "predict_btn": "PREDICT CROP YIELD",
        "download_pdf": "Download PDF Report",
        "total_records": "Total Dataset Records",
        "crop_varieties": "Crop Varieties",
        "states_word": "States",
        "districts_word": "Districts",
        "avg_yield": "Average Crop Yield (t/ha)",
        "across_records": "Across all records",
        "max_yield": "Highest Observed Yield (t/ha)",
        "observed_peak": "Observed peak",
        "best_model": "Selected Best Model",
        "predicted_yield": "Predicted Yield (t/ha)",
        "per_ha_est": "Per hectare estimate",
        "total_production": "Estimated Total Production (t)",
        "selected_crop": "Selected Crop",
        "selected_district": "Selected District",
        "model_used": "Model Used",
        "synthetic_notice": (
            "Demonstration Notice: Currently using a synthetic demonstration dataset "
            "generated for educational and prototyping purposes. Predictions and models "
            "trained on synthetic data are estimates only and are not validated for real-world farming."
        ),
        "estimate_disclaimer": (
            "Note: Predicted yield and total production are statistical estimates based on dataset "
            "patterns and should be verified with local agricultural extension officers."
        ),
        "rec_disclaimer": (
            "Preliminary Guidance: Crop recommendations are derived from dataset statistical profiles "
            "and general agronomic ranges. Verify against local soil testing and regional advice."
        ),
        "advisor_disclaimer": (
            "Advisory Notice: Fertilizer, irrigation, sowing, and what-if guidance provide general "
            "decision support rather than expert-certified agricultural prescriptions."
        ),
        "data_manager_title": "Dataset & Model Management",
        "upload_csv_label": "Upload External CSV Dataset",
        "upload_csv_help": "Upload your own agricultural CSV dataset to re-clean, re-evaluate both models, and update predictions.",
        "required_cols_label": "Required columns",
        "download_sample_csv": "Download Sample CSV (60 rows)",
        "reset_demo_btn": "Reset to Demo Dataset",
        "retrain_btn": "Train / Retrain Models",
        "retrain_uploaded_btn": "Train / Retrain Models on Uploaded CSV",
        "model_eval_heading": "Machine Learning Model Evaluation & Comparison",
        "selected_pipeline_label": "Selected Pipeline",
        "trained_eval_summary": "Trained on {train} rows, evaluated on {test} test rows.",
        "dataset_overview_heading": "Agricultural Dataset Overview",
        "recent_predictions_heading": "Recent Yield Predictions (SQLite Log)",
        # Form & page headings
        "enter_field_details": "Enter Field, Soil, Weather & Crop Details",
        "soil_weather_params": "Soil Nutrients & Weather Parameters",
        "prediction_results": "Prediction Results",
        "state_label": "State",
        "district_label": "District",
        "crop_label": "Crop",
        "season_label": "Season",
        "soil_type_label": "Soil Type",
        "irrigation_label": "Irrigation Type",
        "fertilizer_label": "Fertilizer Used",
        "sowing_month_label": "Sowing Month",
        "soil_ph_label": "Soil pH",
        "nitrogen_label": "Nitrogen Level (kg/ha)",
        "phosphorus_label": "Phosphorus Level (kg/ha)",
        "potassium_label": "Potassium Level (kg/ha)",
        "rainfall_label": "Rainfall (mm)",
        "temperature_label": "Temperature (°C)",
        "humidity_label": "Humidity (%)",
        "area_label": "Land Area (hectares)",
        "soil_climate_profile": "Soil & Climate Profile",
        "recommend_btn": "Recommend Suitable Crops",
        "top_recommended_crop": "Top Recommended Crop",
        "recommended_crop_label": "Recommended Crop",
        "suitability_score_label": "Suitability Score",
        "dataset_avg_yield_label": "Dataset Avg Yield",
        "top_alternatives_heading": "Top Ranked Crop Alternatives",
        "active_field_params": "Active Field Parameters for Advisory",
        "tab_fertilizer": "Fertilizer Guidance",
        "tab_irrigation": "Irrigation Guidance",
        "tab_sowing": "Sowing Guidance",
        "tab_weather": "Weather Risk Alerts",
        "what_if_heading": "What-If Yield Simulator (Simulated Estimates Only)",
        "what_if_caption": "Adjust rainfall, NPK nutrients, fertilizer type, irrigation, or sowing month to simulate how the trained ML model's predicted yield changes.",
        "baseline_est": "Baseline Estimate",
        "simulated_est": "Simulated Estimate",
        "est_difference": "Estimated Difference",
        "export_pdf_heading": "Export Complete Advisory PDF Report",
        "filter_data_heading": "Filter Agricultural Data",
        "model_perf_test_heading": "Model Performance Comparison (Test Split)",
        "about_overview_heading": "Project Overview",
        "about_arch_heading": "System Architecture",
        "about_details_heading": "Active Model & Dataset Details",
        "about_schema_heading": "Expected Dataset Schema",
        # Chart titles
        "chart_crop_avg_yield": "Crop-Wise Average Yield (Tonnes / Hectare)",
        "chart_rainfall_vs_yield": "Rainfall vs Crop Yield",
        "chart_temp_vs_yield": "Temperature vs Crop Yield",
        "chart_soil_ph_dist": "Soil pH Distribution",
        "chart_nutrient_dist": "Soil Nutrient Distribution (N, P, K)",
        "chart_crop_production": "Total Estimated Production by Crop (Tonnes)",
        "chart_corr_heatmap": "Numerical Feature Correlation Heatmap",
        "chart_district_yield": "District-Wise Average Yield",
        "chart_soil_type": "Soil Type vs Average Crop Yield",
        "chart_crop_dist": "Crop Distribution in Dataset",
        "chart_model_cmp": "Machine Learning Model Performance Comparison",
        "chart_what_if": "What-If Yield Simulation Comparison (Estimates Only)",
        "chart_rec_score": "Crop Suitability Score Comparison",
        "chart_feat_imp": "Top Model Feature Drivers (Explainability)",
        "download_project_pdf": "Download Complete Project Report (PDF)",
    },
    "ta": {
        "app_name": "ஸ்மார்ட் ஃபார்ம் AI",
        "dashboard_heading": "AI அடிப்படையிலான பயிர் விளைச்சல் கணிப்பு & ஸ்மார்ட் விவசாய ஆலோசகர்",
        "subtitle": "செயற்கை நுண்ணறிவு மற்றும் தரவு சார்ந்த வேளாண் நுண்ணறிவுடன் விவசாயிகளை மேம்படுத்துதல்",
        "language_label": "Language / மொழி",
        "nav_dashboard": "முகப்பு (Dashboard)",
        "nav_prediction": "பயிர் விளைச்சல் கணிப்பு",
        "nav_recommendation": "பயிர் பரிந்துரை",
        "nav_advisor": "ஸ்மார்ட் விவசாய ஆலோசகர்",
        "nav_analytics": "பகுப்பாய்வு (Analytics)",
        "nav_about": "திட்டம் பற்றி",
        "system_status": "கணினி நிலை",
        "dataset_label": "தரவுத்தொகுப்பு",
        "synthetic_demo": "செயற்கை மாதிரி",
        "uploaded_csv": "பதிவேற்றப்பட்ட CSV",
        "rows_word": "வரிசைகள்",
        "best_model_sidebar": "சிறந்த மாதிரி",
        "predict_btn": "பயிர் விளைச்சலை கணிக்கவும் (PREDICT CROP YIELD)",
        "download_pdf": "PDF அறிக்கையைப் பதிவிறக்கவும்",
        "total_records": "மொத்த தரவு பதிவுகள்",
        "crop_varieties": "பயிர் வகைகள்",
        "states_word": "மாநிலங்கள்",
        "districts_word": "மாவட்டங்கள்",
        "avg_yield": "சராசரி விளைச்சல் (டன்/ஹெக்டேர்)",
        "across_records": "அனைத்து பதிவுகளிலும்",
        "max_yield": "அதிகபட்ச விளைச்சல் (டன்/ஹெக்டேர்)",
        "observed_peak": "அதிகபட்ச பதிவு",
        "best_model": "தேர்ந்தெடுக்கப்பட்ட மாதிரி",
        "predicted_yield": "கணிக்கப்பட்ட விளைச்சல் (டன்/ஹெக்டேர்)",
        "per_ha_est": "ஹெக்டேருக்கு மதிப்பீடு",
        "total_production": "மதிப்பிடப்பட்ட மொத்த உற்பத்தி (டன்)",
        "selected_crop": "தேர்ந்தெடுக்கப்பட்ட பயிர்",
        "selected_district": "தேர்ந்தெடுக்கப்பட்ட மாவட்டம்",
        "model_used": "பயன்படுத்தப்பட்ட மாதிரி",
        "synthetic_notice": (
            "செயல்விளக்க அறிவிப்பு: தற்போது பயிற்சி மற்றும் செயல்விளக்கத்திற்கான செயற்கை தரவுத்தொகுப்பு "
            "பயன்படுத்தப்படுகிறது. இது உண்மையான விவசாய கள ஆய்வுத் தரவு அல்ல; கணிப்புகள் மதிப்பீடுகள் மட்டுமே."
        ),
        "estimate_disclaimer": (
            "குறிப்பு: கணிக்கப்பட்ட விளைச்சல் மற்றும் மொத்த உற்பத்தி தரவுகளின் அடிப்படையிலான மதிப்பீடுகள் மட்டுமே. "
            "உள்ளூர் வேளாண் அலுவலர்களின் ஆலோசனையுடன் உறுதிப்படுத்தவும்."
        ),
        "rec_disclaimer": (
            "ஆரம்ப வழிகாட்டுதல்: பயிர் பரிந்துரைகள் தரவுத்தொகுப்பு மற்றும் பொதுவான வேளாண் வரம்புகளின் "
            "அடிப்படையில் வழங்கப்படுகின்றன. உள்ளூர் மண் பரிசோதனை மூலம் சரிபார்க்கவும்."
        ),
        "advisor_disclaimer": (
            "ஆலோசனை அறிவிப்பு: உரம், நீர்ப்பாசனம் மற்றும் விதைப்பு வழிகாட்டுதல்கள் பொதுவான தகவல்கள் மட்டுமே; "
            "நிபுணர் சான்றளிக்கப்பட்ட பரிந்துரைகள் அல்ல."
        ),
        "data_manager_title": "தரவுத்தொகுப்பு & மாதிரி மேலாண்மை",
        "upload_csv_label": "வெளிப்புற CSV தரவுத்தொகுப்பைப் பதிவேற்றவும்",
        "upload_csv_help": "உங்கள் சொந்த வேளாண் CSV தரவுத்தொகுப்பைப் பதிவேற்றி மாதிரிகளை மீண்டும் பயிற்றுவிக்கலாம்.",
        "required_cols_label": "தேவையான நெடுவரிசைகள்",
        "download_sample_csv": "மாதிரி CSV பதிவிறக்கம் (60 வரிசைகள்)",
        "reset_demo_btn": "மாதிரி தரவிற்கு மீட்டமைக்கவும்",
        "retrain_btn": "மாதிரிகளைப் பயிற்றுவிக்கவும்",
        "retrain_uploaded_btn": "பதிவேற்றிய CSV-இல் மாதிரிகளைப் பயிற்றுவிக்கவும்",
        "model_eval_heading": "இயந்திர கற்றல் மாதிரி மதிப்பீடு & ஒப்பீடு",
        "selected_pipeline_label": "தேர்ந்தெடுக்கப்பட்ட மாதிரி",
        "trained_eval_summary": "{train} வரிசைகளில் பயிற்சி, {test} சோதனை வரிசைகளில் மதிப்பீடு.",
        "dataset_overview_heading": "வேளாண் தரவுத்தொகுப்பு கண்ணோட்டம்",
        "recent_predictions_heading": "சமீபத்திய விளைச்சல் கணிப்புகள் (SQLite பதிவு)",
        # Form & page headings
        "enter_field_details": "நிலம், மண், வானிலை & பயிர் விவரங்களை உள்ளிடவும்",
        "soil_weather_params": "மண் சத்துக்கள் & வானிலை அளவுகள்",
        "prediction_results": "கணிப்பு முடிவுகள்",
        "state_label": "மாநிலம் (State)",
        "district_label": "மாவட்டம் (District)",
        "crop_label": "பயிர் (Crop)",
        "season_label": "பருவம் (Season)",
        "soil_type_label": "மண் வகை (Soil Type)",
        "irrigation_label": "நீர்ப்பாசன முறை (Irrigation)",
        "fertilizer_label": "பயன்படுத்திய உரம் (Fertilizer)",
        "sowing_month_label": "விதைப்பு மாதம் (Sowing Month)",
        "soil_ph_label": "மண் pH அளவு",
        "nitrogen_label": "நைட்ரஜன் அளவு (kg/ha)",
        "phosphorus_label": "பாஸ்பரஸ் அளவு (kg/ha)",
        "potassium_label": "பொட்டாசியம் அளவு (kg/ha)",
        "rainfall_label": "மழை அளவு (mm)",
        "temperature_label": "வெப்பநிலை (°C)",
        "humidity_label": "ஈரப்பதம் (%)",
        "area_label": "நிலப் பரப்பளவு (ஹெக்டேர்)",
        "soil_climate_profile": "மண் & காலநிலை விவரம்",
        "recommend_btn": "பொருத்தமான பயிர்களைப் பரிந்துரைக்கவும்",
        "top_recommended_crop": "முதன்மை பரிந்துரைக்கப்பட்ட பயிர்",
        "recommended_crop_label": "பரிந்துரைக்கப்பட்ட பயிர்",
        "suitability_score_label": "பொருத்த மதிப்பெண்",
        "dataset_avg_yield_label": "தரவு சராசரி விளைச்சல்",
        "top_alternatives_heading": "பரிந்துரைக்கப்பட்ட பயிர் வரிசை",
        "active_field_params": "ஆலோசனைக்கான நில அளவுகள்",
        "tab_fertilizer": "உர வழிகாட்டுதல்",
        "tab_irrigation": "நீர்ப்பாசன வழிகாட்டுதல்",
        "tab_sowing": "விதைப்பு வழிகாட்டுதல்",
        "tab_weather": "வானிலை அபாய எச்சரிக்கைகள்",
        "what_if_heading": "மாற்று நிலை விளைச்சல் உருவகப்படுத்துதல் (மதிப்பீடுகள் மட்டுமே)",
        "what_if_caption": "மழை, NPK சத்துக்கள், உரம், நீர்ப்பாசனம் அல்லது விதைப்பு மாதத்தை மாற்றி கணிப்பு மாற்றத்தைப் பார்க்கவும்.",
        "baseline_est": "அடிப்படை மதிப்பீடு",
        "simulated_est": "உருவகப்படுத்தப்பட்ட மதிப்பீடு",
        "est_difference": "மதிப்பிடப்பட்ட வேறுபாடு",
        "export_pdf_heading": "முழு வேளாண் ஆலோசனை PDF அறிக்கை",
        "filter_data_heading": "வேளாண் தரவை வடிகட்டவும்",
        "model_perf_test_heading": "மாதிரி செயல்திறன் ஒப்பீடு (சோதனைத் தரவு)",
        "about_overview_heading": "திட்டக் கண்ணோட்டம்",
        "about_arch_heading": "கணினி கட்டமைப்பு",
        "about_details_heading": "செயலில் உள்ள மாதிரி & தரவு விவரங்கள்",
        "about_schema_heading": "எதிர்பார்க்கப்படும் தரவு அமைப்பு",
        # Chart titles
        "chart_crop_avg_yield": "பயிர் வாரியான சராசரி விளைச்சல் (டன் / ஹெக்டேர்)",
        "chart_rainfall_vs_yield": "மழை அளவு மற்றும் பயிர் விளைச்சல்",
        "chart_temp_vs_yield": "வெப்பநிலை மற்றும் பயிர் விளைச்சல்",
        "chart_soil_ph_dist": "மண் pH பரவல்",
        "chart_nutrient_dist": "மண் சத்துப் பரவல் (N, P, K)",
        "chart_crop_production": "பயிர் வாரியான மொத்த மதிப்பிடப்பட்ட உற்பத்தி (டன்)",
        "chart_corr_heatmap": "எண் அம்சங்களின் தொடர்பு வரைபடம்",
        "chart_district_yield": "மாவட்ட வாரியான சராசரி விளைச்சல்",
        "chart_soil_type": "மண் வகை மற்றும் சராசரி விளைச்சல்",
        "chart_crop_dist": "தரவுத்தொகுப்பில் பயிர் பகிர்வு",
        "chart_model_cmp": "இயந்திர கற்றல் மாதிரி செயல்திறன் ஒப்பீடு",
        "chart_what_if": "மாற்று நிலை விளைச்சல் ஒப்பீடு (மதிப்பீடுகள் மட்டுமே)",
        "chart_rec_score": "பயிர் பொருத்த மதிப்பெண் ஒப்பீடு",
        "chart_feat_imp": "முக்கிய விளைச்சல் கணிப்பு காரணிகள்",
        "download_project_pdf": "முழு திட்ட அறிக்கை (PDF) பதிவிறக்கம்",
    },
}


def t(key: str, lang: str = "en") -> str:
    """Return translated UI string for the requested language key."""
    return TRANSLATIONS.get(lang, TRANSLATIONS["en"]).get(key, TRANSLATIONS["en"].get(key, key))
