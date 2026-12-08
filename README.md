# SMART FARM AI — AI-Based Crop Yield Prediction & Smart Farming Advisor

> *"Empowering Farmers with Artificial Intelligence and Data-Driven Agricultural Insights"*

## 1. Project Introduction
**SMART FARM AI** is an end-to-end machine learning and agricultural decision-support web application built with **Python**, **Scikit-learn**, **Plotly**, **ReportLab**, and **Streamlit**. It estimates crop yield (tonnes/hectare) and total production (tonnes) from soil, weather, and management parameters, recommends suitable crops, provides transparent fertilizer/irrigation/sowing/weather guidance, supports interactive "What-If" simulations, and exports downloadable PDF advisory reports.

## 2. Problem Statement
Farmers and agricultural planners frequently make high-stakes decisions about crop selection, fertilization, and irrigation without unified access to predictive analytics or integrated soil-weather diagnostics. Yield outcomes vary sharply with soil pH, NPK balance, rainfall, temperature, sowing timing, and irrigation method.

## 3. Project Objectives
- Build a leak-free, reproducible machine learning pipeline to predict crop yield from 16 soil, weather, location, and management features.
- Compare multiple regression models (`RandomForestRegressor` and `GradientBoostingRegressor`) using `MAE`, `RMSE`, and `R²`.
- Support external CSV dataset uploads with schema validation, duplicate removal, missing value imputation, and outlier capping.
- Provide transparent, rule-based and dataset-grounded crop recommendations, NPK fertilizer guidance, irrigation advice, sowing-window checks, and weather risk alerts.
- Deliver an interactive green-and-white Streamlit dashboard with English / Tamil (`தமிழ்`) UI switching, dynamic Plotly analytics, and ReportLab PDF export.

## 4. Key Features
- **Dashboard (`app.py`)**: KPI summary cards, CSV dataset uploader & validator, one-click model retraining, model comparison metrics, overview charts, and optional SQLite prediction history log.
- **Crop Yield Prediction (`pages/1_Crop_Prediction.py`)**: 16-field interactive prediction form, range validation, predicted yield (`t/ha`), total production (`Yield × Area_Hectares`), and instant PDF download.
- **Crop Recommendation (`pages/2_Crop_Recommendation.py`)**: Ranks suitable crops with transparent suitability scores (`0–100`), soil/rainfall/temperature fit explanations, and comparison chart.
- **Smart Farming Advisor (`pages/3_Smart_Farming_Advisor.py`)**: Fertilizer & pH analysis, irrigation & water demand guidance, sowing window check, weather risk alerts, interactive What-If yield simulator, and downloadable PDF advisory report.
- **Analytics Dashboard (`pages/4_Analytics_Dashboard.py`)**: Multi-filter (`State`, `District`, `Crop`, `Season`) interactive Plotly charts covering crop yields, production, rainfall/temperature scatter plots, soil pH & NPK distributions, correlation heatmap, and district/soil comparisons.
- **About Project (`pages/5_About_Project.py`)**: Architecture overview, dataset schema, and responsible AI transparency notice.

## 5. Technology Stack
- **Frontend**: Streamlit, Custom CSS, Plotly
- **Backend & Storage**: Python, CSV, SQLite (`sqlite3`)
- **Machine Learning**: Pandas, NumPy, Scikit-learn (`ColumnTransformer`, `Pipeline`, `RandomForestRegressor`, `GradientBoostingRegressor`), Joblib
- **Reporting**: ReportLab (PDF generation)
- **Testing**: Pytest + Streamlit `AppTest`

## 6. System Architecture
```
+-----------------------+       +----------------------------------+
|   Streamlit Frontend  | ----> |  Input Validation & Session State |
| (app.py & pages/*.py) |       +----------------------------------+
+-----------------------+                         |
           |                                      v
           |                    +----------------------------------+
           +------------------> |   Data & ML Pipeline (src/)      |
           |                    | - data_preprocessing.py          |
           |                    | - train_model.py                 |
           |                    | - prediction.py (+ SQLite log)   |
           |                    +----------------------------------+
           |                                      |
           v                                      v
+-----------------------+       +----------------------------------+
| Advisory & Reporting  | <---- | Saved Pipeline (.pkl via Joblib) |
| - recommendations.py  |       +----------------------------------+
| - visualization.py    |
| - report_generator.py |
+-----------------------+
```

## 7. Project Workflow
1. Load bundled synthetic demonstration CSV (`data/crop_yield_dataset.csv`) or user-uploaded CSV.
2. Validate required 17 columns (`validate_dataset_columns`).
3. Clean data (`clean_dataset`): deduplicate, drop invalid target rows, impute missing values, and cap extreme outliers.
4. Split into reproducible 80/20 train/test sets (`prepare_train_test_split`, `random_state=42`) before fitting `ColumnTransformer` to prevent target leakage.
5. Train `RandomForestRegressor` and `GradientBoostingRegressor` inside separate `Pipeline` objects, evaluate (`MAE`, `RMSE`, `R²`), and persist the best pipeline to `models/crop_yield_model.pkl`.
6. Serve predictions, crop recommendations, smart farming advisories, interactive Plotly analytics, and ReportLab PDF reports.

## 8. Dataset Description
Required columns (17):
`State`, `District`, `Crop`, `Season`, `Soil_Type`, `Soil_pH`, `Nitrogen`, `Phosphorus`, `Potassium`, `Rainfall_mm`, `Temperature_C`, `Humidity`, `Area_Hectares`, `Irrigation`, `Fertilizer_Used`, `Sowing_Month`, `Yield_Ton_Per_Hectare`.

> **Synthetic Data Notice:** The default dataset (`data/crop_yield_dataset.csv`, 1,500 generated records + 3 injected duplicates/5 missing entries to exercise cleaning) and `data/sample_data.csv` (60 rows) are **synthetic demonstration datasets** created for prototyping and educational use. They are **not** real agricultural survey data, and models trained on synthetic data are **not validated for real-world farming decisions**.

## 9. Machine Learning Algorithms & Evaluation
Both algorithms use identical leak-free preprocessing (`StandardScaler` + median imputation for numeric columns; `OneHotEncoder(handle_unknown="ignore")` + most-frequent imputation for categorical columns):

| Model | MAE | RMSE | R² |
| --- | ---: | ---: | ---: |
| Random Forest Regressor | 1.6136 | 4.3834 | 0.9631 |
| Gradient Boosting Regressor | 1.5178 | 4.0895 | 0.9679 |

*Evaluation measured on the 20% held-out test split (300 rows) of the cleaned 1,500-row synthetic demonstration dataset. **Gradient Boosting Regressor** was selected and saved to `models/crop_yield_model.pkl`.*

## 10. Installation & Running the Application
```bash
# 1. (Optional) Create and activate a virtual environment
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. Generate demonstration dataset & train/save the ML model
python -m src.train_model

# 4. Run the Streamlit web application
streamlit run app.py
# Or if streamlit is not on PATH:
python -m streamlit run app.py

# 5. Run automated tests
python -m pytest -v
```

## 11. Screenshots Section
- **Dashboard**: KPI cards, CSV uploader, model comparison chart, crop overview.
- **Crop Yield Prediction**: 16-field reactive form, metric cards, and PDF export button.
- **Crop Recommendation**: Soil/climate suitability scoring and ranked crop table.
- **Smart Farming Advisor**: Fertilizer/irrigation/sowing/weather tabs and What-If simulator.
- **Analytics Dashboard**: Multi-filter Plotly EDA visualizations.

*(Capture live screenshots from `http://localhost:8501` after launching the app.)*

## 12. Future Enhancements
- Integration with real regional soil health card APIs and live meteorological forecasts.
- District-level multi-year historical crop yield datasets from verified government portals.
- Multilingual voice assistance and expanded Tamil/regional agronomic translations.
- Crop disease image classification companion module.
