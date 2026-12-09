# Machine Learning & Explainability Documentation

## Feature Engineering (`backend/app/ml/preprocessing.py`)
Derived leak-free features computed inside `AgriculturalFeatureEngineer`:
- `Growing_Degree_Days = max(0, Temperature_C - 10) * 120`
- `Rainfall_Deficit = max(0, 900 - Rainfall_mm)`
- `Dry_Spell_Length`
- `Soil_Fertility_Index = (N/140 + P/70 + K/70 + Organic_Carbon) / 4`
- `Seasonal_Weather_Score = (Solar_Radiation/20) * (Humidity/70)`

## Temporal Split & Conformal Calibration
- Temporal split (`Year < 2024` train, `Year >= 2024` test) prevents future leakage.
- 15% calibration slice inside training computes 90% split-conformal quantile `q90` for calibrated prediction intervals `[max(0.05, y_hat - q90), y_hat + q90]`.

## Observed Evaluation Results (Synthetic Multi-Year Demo Dataset: 1,800 rows)
| Model | MAE | RMSE | R² |
| --- | ---: | ---: | ---: |
| Linear Regression | 2.7603 | 5.6343 | 0.9457 |
| Ridge Regression | 2.7636 | 5.6280 | 0.9458 |
| Random Forest | 1.6020 | 4.4685 | 0.9658 |
| XGBoost | 1.2627 | 3.6351 | 0.9774 |
| LightGBM | 1.4035 | 3.8399 | 0.9748 |
| CatBoost *(Selected Best)* | 1.3162 | 3.3416 | 0.9809 |
| Stacking Ensemble | 1.3662 | 3.9586 | 0.9732 |
| PyTorch LSTM (Weather Sequence) | 3.3303 | 7.0442 | 0.9151 |

- **GroupKFold Cross-Validation**: By Year (4 folds): Mean RMSE = `3.3421`, Mean R² = `0.9818` | By District (4 folds): Mean RMSE = `3.3036`, Mean R² = `0.9819`.
- **Explainability**: `shap.TreeExplainer` produces per-prediction positive/negative feature attributions.

> **Data Notice**: Default metrics come from `backend/datasets/historical_crop_yield_demo.csv` (synthetic demonstration data). Upload verified ICRISAT / government / Soil Health Card CSV datasets via Admin Control Panel for regional validation.
