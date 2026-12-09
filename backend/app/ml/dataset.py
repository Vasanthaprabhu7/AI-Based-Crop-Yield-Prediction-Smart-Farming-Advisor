"""Synthetic agricultural dataset generator and external CSV validator/loader."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from backend.app.config import DEFAULT_DATASET_PATH, SAMPLE_UPLOAD_PATH

STATE_DISTRICTS_COORDS: dict[str, dict[str, tuple[float, float]]] = {
    "Tamil Nadu": {
        "Ariyalur": (11.1401, 79.0786),
        "Chengalpattu": (12.6921, 79.9760),
        "Chennai": (13.0827, 80.2707),
        "Coimbatore": (11.0168, 76.9558),
        "Cuddalore": (11.7480, 79.7714),
        "Dharmapuri": (12.1211, 78.1582),
        "Dindigul": (10.3624, 77.9695),
        "Erode": (11.3410, 77.7172),
        "Kallakurichi": (11.7384, 78.9639),
        "Kancheepuram": (12.8342, 79.7036),
        "Kanniyakumari": (8.0883, 77.5385),
        "Karur": (10.9601, 78.0766),
        "Krishnagiri": (12.5186, 78.2137),
        "Madurai": (9.9252, 78.1198),
        "Mayiladuthurai": (11.1025, 79.6526),
        "Nagapattinam": (10.7672, 79.8449),
        "Namakkal": (11.2189, 78.1674),
        "Nilgiris": (11.4916, 76.7337),
        "Perambalur": (11.2324, 78.8800),
        "Pudukkottai": (10.3797, 78.8208),
        "Ramanathapuram": (9.3639, 78.8395),
        "Ranipet": (12.9224, 79.3335),
        "Salem": (11.6643, 78.1460),
        "Sivaganga": (9.8433, 78.4809),
        "Tenkasi": (8.9594, 77.3161),
        "Thanjavur": (10.7870, 79.1378),
        "Theni": (10.0104, 77.4768),
        "Thoothukudi": (8.7642, 78.1348),
        "Tiruchirappalli": (10.7905, 78.7047),
        "Tirunelveli": (8.7139, 77.7567),
        "Tirupathur": (12.4965, 78.5679),
        "Tiruppur": (11.1085, 77.3411),
        "Tiruvallur": (13.1438, 79.9089),
        "Tiruvannamalai": (12.2253, 79.0747),
        "Tiruvarur": (10.7661, 79.6344),
        "Vellore": (12.9165, 79.1325),
        "Viluppuram": (11.9401, 79.4861),
        "Virudhunagar": (9.5680, 77.9624),
    },
    "Punjab": {
        "Amritsar": (31.6340, 74.8723),
        "Barnala": (30.3745, 75.5487),
        "Bathinda": (30.2110, 74.9455),
        "Faridkot": (30.6769, 74.7583),
        "Fatehgarh Sahib": (30.6435, 76.3970),
        "Fazilka": (30.4021, 74.0285),
        "Ferozepur": (30.9257, 74.6131),
        "Gurdaspur": (32.0419, 75.4053),
        "Hoshiarpur": (31.5143, 75.9115),
        "Jalandhar": (31.3260, 75.5762),
        "Kapurthala": (31.3801, 75.3800),
        "Ludhiana": (30.9010, 75.8573),
        "Mansa": (29.9885, 75.4017),
        "Moga": (30.8165, 75.1717),
        "Pathankot": (32.2643, 75.6421),
        "Patiala": (30.3398, 76.3869),
        "Rupnagar": (30.9661, 76.5231),
        "Sangrur": (30.2458, 75.8421),
        "SAS Nagar (Mohali)": (30.7046, 76.7179),
        "Tarn Taran": (31.4519, 74.9278),
    },
    "Maharashtra": {
        "Ahmednagar": (19.0948, 74.7480),
        "Akola": (20.7002, 77.0082),
        "Amravati": (20.9320, 77.7523),
        "Aurangabad": (19.8762, 75.3433),
        "Beed": (18.9891, 75.7601),
        "Bhandara": (21.1669, 79.6500),
        "Buldhana": (20.5293, 76.1842),
        "Chandrapur": (19.9615, 79.2961),
        "Dhule": (20.9042, 74.7749),
        "Jalgaon": (21.0077, 75.5626),
        "Jalna": (19.8347, 75.8816),
        "Kolhapur": (16.7050, 74.2433),
        "Latur": (18.4088, 76.5604),
        "Nagpur": (21.1458, 79.0882),
        "Nanded": (19.1383, 77.3210),
        "Nashik": (19.9975, 73.7898),
        "Osmanabad": (18.1853, 76.0420),
        "Parbhani": (19.2608, 76.7748),
        "Pune": (18.5204, 73.8567),
        "Sangli": (16.8524, 74.5815),
        "Satara": (17.6805, 74.0183),
        "Solapur": (17.6599, 75.9064),
        "Wardha": (20.7453, 78.6022),
        "Yavatmal": (20.3888, 78.1204),
    },
    "Karnataka": {
        "Bagalkot": (16.1691, 75.6615),
        "Ballari": (15.1394, 76.9214),
        "Belagavi": (15.8497, 74.4977),
        "Bengaluru Rural": (13.2847, 77.6078),
        "Bidar": (17.9104, 77.5199),
        "Chamarajanagar": (11.9261, 76.9437),
        "Chikkamagaluru": (13.3161, 75.7720),
        "Dakshina Kannada": (12.8438, 75.2479),
        "Davanagere": (14.4644, 75.9218),
        "Dharwad": (15.4589, 75.0078),
        "Hassan": (13.0033, 76.1004),
        "Haveri": (14.7951, 75.3991),
        "Kalaburagi": (17.3297, 76.8343),
        "Kodagu": (12.3375, 75.8069),
        "Kolar": (13.1362, 78.1291),
        "Mandya": (12.5218, 76.8951),
        "Mysuru": (12.2958, 76.6394),
        "Raichur": (16.2076, 77.3463),
        "Shivamogga": (13.9299, 75.5681),
        "Tumakuru": (13.3379, 77.1173),
        "Udupi": (13.3409, 74.7421),
        "Vijayapura": (16.8302, 75.7100),
    },
    "Andhra Pradesh": {
        "Anantapur": (14.6819, 77.6006),
        "Chittoor": (13.2172, 79.1003),
        "East Godavari": (16.9891, 82.2475),
        "Eluru": (16.7107, 81.0952),
        "Guntur": (16.3067, 80.4365),
        "Kadapa": (14.4673, 78.8242),
        "Kakinada": (16.9891, 82.2475),
        "Krishna": (16.6100, 80.7214),
        "Kurnool": (15.8281, 78.0373),
        "Nandyal": (15.4786, 78.4836),
        "Nellore": (14.4426, 79.9865),
        "Prakasam": (15.5057, 80.0499),
        "Srikakulam": (18.2949, 83.8938),
        "Tirupati": (13.6288, 79.4192),
        "Visakhapatnam": (17.6868, 83.2185),
        "Vizianagaram": (18.1067, 83.3956),
        "West Godavari": (16.5449, 81.5212),
    },
    "Uttar Pradesh": {
        "Agra": (27.1767, 78.0081),
        "Aligarh": (27.8974, 78.0880),
        "Ayodhya": (26.7922, 82.1998),
        "Bareilly": (28.3670, 79.4304),
        "Gorakhpur": (26.7606, 83.3732),
        "Jhansi": (25.4484, 78.5685),
        "Kanpur": (26.4499, 80.3319),
        "Lucknow": (26.8467, 80.9462),
        "Mathura": (27.4924, 77.6737),
        "Meerut": (28.9845, 77.7064),
        "Moradabad": (28.8386, 78.7733),
        "Muzaffarnagar": (29.4727, 77.7085),
        "Prayagraj": (25.4358, 81.8463),
        "Saharanpur": (29.9680, 77.5552),
        "Varanasi": (25.3176, 82.9739),
    },
    "Kerala": {
        "Alappuzha": (9.4981, 76.3388),
        "Ernakulam": (9.9816, 76.2999),
        "Idukki": (9.9189, 77.1025),
        "Kannur": (11.8745, 75.3704),
        "Kasaragod": (12.4996, 74.9869),
        "Kollam": (8.8932, 76.6141),
        "Kottayam": (9.5916, 76.5222),
        "Kozhikode": (11.2588, 75.7804),
        "Malappuram": (11.0510, 76.0711),
        "Palakkad": (10.7867, 76.6548),
        "Pathanamthitta": (9.2648, 76.7870),
        "Thiruvananthapuram": (8.5241, 76.9366),
        "Thrissur": (10.5276, 76.2144),
        "Wayanad": (11.6854, 76.1320),
    },
    "Telangana": {
        "Adilabad": (19.6641, 78.5320),
        "Karimnagar": (18.4386, 79.1288),
        "Khammam": (17.2473, 80.1514),
        "Mahabubnagar": (16.7488, 78.0035),
        "Medak": (18.0453, 78.2608),
        "Nalgonda": (17.0575, 79.2690),
        "Nizamabad": (18.6725, 78.0941),
        "Rangareddy": (17.3850, 78.4867),
        "Siddipet": (18.1019, 78.8521),
        "Warangal": (17.9689, 79.5941),
    },
    "Madhya Pradesh": {
        "Bhopal": (23.2599, 77.4126),
        "Gwalior": (26.2183, 78.1828),
        "Indore": (22.7196, 75.8577),
        "Jabalpur": (23.1815, 79.9864),
        "Rewa": (24.5362, 81.3037),
        "Sagar": (23.8388, 78.7378),
        "Satna": (24.6005, 80.8322),
        "Ujjain": (23.1765, 75.7885),
    },
    "West Bengal": {
        "Bankura": (23.2324, 87.0716),
        "Birbhum": (23.8402, 87.6186),
        "Hooghly": (22.8963, 88.2461),
        "Howrah": (22.5958, 88.2636),
        "Jalpaiguri": (26.5435, 88.7196),
        "Malda": (25.0108, 88.1411),
        "Murshidabad": (24.1759, 88.2802),
        "Nadia": (23.4710, 88.5565),
        "Purba Bardhaman": (23.2324, 87.8615),
        "Purba Medinipur": (21.9373, 87.7763),
    },
}

CROP_PROFILES: dict[str, dict[str, Any]] = {
    "Rice": {"base": 4.3, "ph": 6.2, "rain": 1350.0, "temp": 27.0, "hum": 78.0, "varieties": ["IR-64", "ADT-43", "Ponni"], "seasons": ["Kharif", "Rabi"], "soils": ["Alluvial", "Clay", "Loamy"], "months": ["June", "July", "November"]},
    "Wheat": {"base": 3.9, "ph": 6.8, "rain": 560.0, "temp": 20.0, "hum": 58.0, "varieties": ["HD-2967", "PBW-550"], "seasons": ["Rabi"], "soils": ["Alluvial", "Loamy", "Clay"], "months": ["November", "December"]},
    "Maize": {"base": 4.6, "ph": 6.5, "rain": 760.0, "temp": 25.0, "hum": 65.0, "varieties": ["DHM-117", "CO-6"], "seasons": ["Kharif", "Rabi"], "soils": ["Loamy", "Alluvial", "Red"], "months": ["June", "July", "January"]},
    "Sugarcane": {"base": 74.0, "ph": 6.8, "rain": 1400.0, "temp": 29.0, "hum": 72.0, "varieties": ["CO-86032", "CO-0238"], "seasons": ["Whole Year"], "soils": ["Alluvial", "Black", "Loamy"], "months": ["January", "February", "October"]},
    "Cotton": {"base": 2.5, "ph": 7.1, "rain": 700.0, "temp": 28.0, "hum": 60.0, "varieties": ["Bt-Bunny", "Suraj"], "seasons": ["Kharif"], "soils": ["Black", "Alluvial", "Red"], "months": ["May", "June", "July"]},
    "Groundnut": {"base": 2.35, "ph": 6.3, "rain": 620.0, "temp": 27.0, "hum": 62.0, "varieties": ["TMV-7", "VRI-2"], "seasons": ["Kharif", "Rabi"], "soils": ["Sandy", "Red", "Loamy"], "months": ["June", "July", "December"]},
    "Soybean": {"base": 2.15, "ph": 6.4, "rain": 730.0, "temp": 26.0, "hum": 66.0, "varieties": ["JS-335", "JS-95-60"], "seasons": ["Kharif"], "soils": ["Black", "Loamy"], "months": ["June", "July"]},
    "Millet": {"base": 2.05, "ph": 6.6, "rain": 460.0, "temp": 30.0, "hum": 52.0, "varieties": ["CO-7", "ICMV-221"], "seasons": ["Kharif", "Rabi"], "soils": ["Sandy", "Red", "Loamy"], "months": ["June", "July", "October"]},
}

IRRIGATION_TYPES = ["Drip", "Sprinkler", "Canal", "Tube Well", "Rainfed"]
FERTILIZER_TYPES = ["NPK Balanced", "DAP + Potash", "Urea Rich", "Organic", "Minimal"]

CORE_REQUIRED_COLUMNS = [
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

FULL_COLUMNS = CORE_REQUIRED_COLUMNS + [
    "Year",
    "Crop_Variety",
    "Organic_Carbon",
    "Solar_Radiation",
    "NDVI",
    "Dry_Spell_Days",
]


def generate_synthetic_demo_dataset(n_samples: int = 1800, random_state: int = 42) -> pd.DataFrame:
    """Create a multi-year synthetic demonstration dataset with realistic agronomic patterns."""
    rng = np.random.default_rng(random_state)
    states = list(STATE_DISTRICTS_COORDS.keys())
    crops = list(CROP_PROFILES.keys())
    years = [2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025]

    irr_mult_map = {"Drip": 1.14, "Sprinkler": 1.09, "Canal": 1.04, "Tube Well": 1.06, "Rainfed": 0.86}
    fert_mult_map = {"NPK Balanced": 1.12, "DAP + Potash": 1.07, "Urea Rich": 1.03, "Organic": 1.01, "Minimal": 0.84}

    rows: list[dict[str, Any]] = []
    for _ in range(n_samples):
        state = str(rng.choice(states))
        district = str(rng.choice(list(STATE_DISTRICTS_COORDS[state].keys())))
        crop = str(rng.choice(crops))
        prof = CROP_PROFILES[crop]
        year = int(rng.choice(years))
        season = str(rng.choice(prof["seasons"]))
        variety = str(rng.choice(prof["varieties"]))

        soil_type = str(rng.choice(prof["soils"])) if rng.random() < 0.84 else str(rng.choice(["Alluvial", "Black", "Red", "Loamy", "Sandy", "Clay"]))
        soil_bonus = 1.06 if soil_type in prof["soils"] else 0.91

        irrigation = str(rng.choice(IRRIGATION_TYPES, p=[0.20, 0.16, 0.24, 0.22, 0.18]))
        fertilizer = str(rng.choice(FERTILIZER_TYPES, p=[0.30, 0.22, 0.20, 0.16, 0.12]))
        sowing_month = str(rng.choice(prof["months"])) if rng.random() < 0.85 else str(rng.choice(["March", "April", "August", "September"]))
        month_bonus = 1.05 if sowing_month in prof["months"] else 0.88

        soil_ph = float(np.clip(rng.normal(prof["ph"], 0.6), 4.5, 8.8))
        nitrogen = float(np.clip(rng.normal(95, 32), 15, 240))
        phosphorus = float(np.clip(rng.normal(48, 16), 10, 140))
        potassium = float(np.clip(rng.normal(50, 18), 10, 190))
        organic_carbon = float(np.clip(rng.normal(0.72, 0.22), 0.15, 2.2))

        rainfall = float(np.clip(rng.normal(prof["rain"], prof["rain"] * 0.25), 140, 2700))
        temperature = float(np.clip(rng.normal(prof["temp"], 3.6), 11.0, 42.0))
        humidity = float(np.clip(rng.normal(prof["hum"], 9.5), 25.0, 95.0))
        solar_rad = float(np.clip(rng.normal(18.5, 3.2), 8.0, 29.0))
        dry_spell = float(np.clip(rng.normal(max(2.0, 18.0 - rainfall / 120.0), 3.0), 0.0, 35.0))
        ndvi = float(np.clip(0.45 + 0.0012 * nitrogen + 0.08 * organic_carbon - 0.008 * dry_spell + rng.normal(0, 0.05), 0.15, 0.92))
        area = float(np.round(np.clip(rng.lognormal(mean=0.75, sigma=0.7), 0.3, 40.0), 2))

        ph_penalty = max(0.65, 1.0 - 0.11 * abs(soil_ph - prof["ph"]) ** 1.4)
        rain_ratio = (rainfall - prof["rain"]) / max(prof["rain"], 1.0)
        rain_factor = max(0.55, 1.04 - 0.45 * (rain_ratio ** 2))
        temp_factor = max(0.60, 1.03 - 0.008 * ((temperature - prof["temp"]) ** 2))
        nutrient_factor = 0.92 + 0.07 * np.tanh((nitrogen - 85) / 40.0) + 0.05 * np.tanh((phosphorus - 45) / 25.0) + 0.04 * np.tanh((potassium - 45) / 30.0)
        ndvi_factor = 0.88 + 0.24 * ndvi
        irr_mult = irr_mult_map[irrigation] * (0.80 if irrigation == "Rainfed" and rainfall < prof["rain"] * 0.75 else 1.0)
        year_trend = 1.0 + 0.004 * (year - 2018)
        noise = float(rng.normal(1.0, 0.05))

        yield_val = float(
            np.round(
                np.clip(
                    prof["base"] * soil_bonus * month_bonus * ph_penalty * rain_factor * temp_factor * nutrient_factor * ndvi_factor * irr_mult * fert_mult_map[fertilizer] * year_trend * noise,
                    0.25,
                    135.0,
                ),
                2,
            )
        )

        rows.append(
            {
                "State": state,
                "District": district,
                "Crop": crop,
                "Season": season,
                "Soil_Type": soil_type,
                "Soil_pH": round(soil_ph, 2),
                "Nitrogen": round(nitrogen, 1),
                "Phosphorus": round(phosphorus, 1),
                "Potassium": round(potassium, 1),
                "Rainfall_mm": round(rainfall, 1),
                "Temperature_C": round(temperature, 1),
                "Humidity": round(humidity, 1),
                "Area_Hectares": area,
                "Irrigation": irrigation,
                "Fertilizer_Used": fertilizer,
                "Sowing_Month": sowing_month,
                "Yield_Ton_Per_Hectare": yield_val,
                "Year": year,
                "Crop_Variety": variety,
                "Organic_Carbon": round(organic_carbon, 2),
                "Solar_Radiation": round(solar_rad, 2),
                "NDVI": round(ndvi, 3),
                "Dry_Spell_Days": round(dry_spell, 1),
            }
        )

    df = pd.DataFrame(rows, columns=FULL_COLUMNS)
    # Inject small controlled imperfections to exercise cleaning
    df.loc[4, "Soil_pH"] = np.nan
    df.loc[19, "Nitrogen"] = np.nan
    df.loc[41, "Rainfall_mm"] = np.nan
    df = pd.concat([df, df.iloc[[3, 14]].copy()], ignore_index=True)
    return df


def save_demo_datasets(
    dataset_path: Path = DEFAULT_DATASET_PATH,
    sample_path: Path = SAMPLE_UPLOAD_PATH,
) -> pd.DataFrame:
    """Persist synthetic historical demo dataset and a clean 60-row upload sample."""
    dataset_path.parent.mkdir(parents=True, exist_ok=True)
    df = generate_synthetic_demo_dataset()
    df.to_csv(dataset_path, index=False)
    df.dropna().drop_duplicates().head(60).to_csv(sample_path, index=False)
    return df


def validate_and_normalize_dataframe(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Validate required columns, fill optional engineered columns, deduplicate, impute, and cap outliers."""
    if df is None or df.empty:
        raise ValueError("Uploaded dataset is empty.")

    working = df.copy()
    working.columns = [str(c).strip() for c in working.columns]

    missing = [col for col in CORE_REQUIRED_COLUMNS if col not in working.columns]
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")

    # Backfill optional multi-year/satellite columns when an external 17-col CSV is uploaded
    defaults = {
        "Year": 2024,
        "Crop_Variety": "Standard",
        "Organic_Carbon": 0.65,
        "Solar_Radiation": 18.5,
        "NDVI": 0.58,
        "Dry_Spell_Days": 7.0,
    }
    for opt_col, default_val in defaults.items():
        if opt_col not in working.columns:
            working[opt_col] = default_val

    initial_rows = len(working)
    working = working.drop_duplicates().reset_index(drop=True)
    duplicates_removed = initial_rows - len(working)

    numeric_cols = [
        "Soil_pH", "Nitrogen", "Phosphorus", "Potassium", "Rainfall_mm",
        "Temperature_C", "Humidity", "Area_Hectares", "Year", "Organic_Carbon",
        "Solar_Radiation", "NDVI", "Dry_Spell_Days", "Yield_Ton_Per_Hectare",
    ]
    cat_cols = [
        "State", "District", "Crop", "Season", "Soil_Type",
        "Irrigation", "Fertilizer_Used", "Sowing_Month", "Crop_Variety",
    ]

    for col in numeric_cols:
        working[col] = pd.to_numeric(working[col], errors="coerce")

    working = working.dropna(subset=["Yield_Ton_Per_Hectare"])
    working = working[working["Yield_Ton_Per_Hectare"] > 0].reset_index(drop=True)

    missing_imputed = 0
    for col in cat_cols:
        working[col] = working[col].astype("string").str.strip()
        na_mask = working[col].isna() | (working[col] == "") | (working[col].str.lower() == "nan")
        if na_mask.any():
            mode_vals = working.loc[~na_mask, col].mode()
            fill_val = str(mode_vals.iloc[0]) if not mode_vals.empty else "Unknown"
            missing_imputed += int(na_mask.sum())
            working.loc[na_mask, col] = fill_val
        working[col] = working[col].astype(str)

    for col in numeric_cols:
        if col == "Yield_Ton_Per_Hectare":
            continue
        na_cnt = int(working[col].isna().sum())
        if na_cnt > 0:
            med = float(working[col].median()) if not working[col].dropna().empty else 0.0
            working[col] = working[col].fillna(med)
            missing_imputed += na_cnt

    # Physical domain bounds
    bounds = {
        "Soil_pH": (3.5, 9.5),
        "Nitrogen": (0.0, 350.0),
        "Phosphorus": (0.0, 250.0),
        "Potassium": (0.0, 350.0),
        "Rainfall_mm": (0.0, 4500.0),
        "Temperature_C": (-5.0, 52.0),
        "Humidity": (5.0, 100.0),
        "Area_Hectares": (0.05, 10000.0),
        "Organic_Carbon": (0.05, 5.0),
        "Solar_Radiation": (1.0, 35.0),
        "NDVI": (-0.2, 1.0),
        "Dry_Spell_Days": (0.0, 90.0),
        "Yield_Ton_Per_Hectare": (0.05, 160.0),
    }
    outliers_capped = 0
    for col, (low, high) in bounds.items():
        capped = int(((working[col] < low) | (working[col] > high)).sum())
        outliers_capped += capped
        working[col] = working[col].clip(lower=low, upper=high)

    report = {
        "initial_rows": initial_rows,
        "final_rows": len(working),
        "duplicates_removed": duplicates_removed,
        "missing_values_imputed": missing_imputed,
        "outliers_capped": outliers_capped,
    }
    return working[FULL_COLUMNS].copy(), report


def load_or_create_demo_dataset(dataset_path: Path = DEFAULT_DATASET_PATH) -> tuple[pd.DataFrame, dict[str, Any], bool]:
    """Load dataset CSV or generate demonstration CSV if absent."""
    is_synthetic = False
    if not dataset_path.exists():
        save_demo_datasets(dataset_path=dataset_path)
        is_synthetic = True
    else:
        is_synthetic = dataset_path.resolve() == DEFAULT_DATASET_PATH.resolve()

    raw = pd.read_csv(dataset_path)
    cleaned, report = validate_and_normalize_dataframe(raw)
    return cleaned, report, is_synthetic
