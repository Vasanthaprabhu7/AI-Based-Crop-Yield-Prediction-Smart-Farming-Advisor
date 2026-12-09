"""Interactive Plotly chart builders for EDA and Analytics dashboards."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.config import NUMERIC_COLUMNS, TARGET_COLUMN, t

GREEN_PALETTE = [
    "#1B5E20",
    "#2E7D32",
    "#43A047",
    "#66BB6A",
    "#81C784",
    "#00796B",
    "#558B2F",
    "#9CCC65",
]


def _style_fig(fig: go.Figure, height: int = 410) -> go.Figure:
    """Apply consistent clean typography, light background, and non-overlapping title/legend."""
    fig.update_layout(
        template="plotly_white",
        height=height,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        margin=dict(l=45, r=25, t=92, b=50),
        title=dict(
            font=dict(size=15, color="#14452F"),
            x=0.01,
            xanchor="left",
            y=0.96,
            yanchor="top",
        ),
        font=dict(family="Segoe UI, sans-serif", size=12, color="#1B2A22"),
        legend=dict(
            title_text="",
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0.0,
        ),
    )
    fig.update_xaxes(showgrid=False, linecolor="#D1D5DB", tickfont=dict(color="#374151"))
    fig.update_yaxes(gridcolor="#EEF2EF", linecolor="#D1D5DB", tickfont=dict(color="#374151"))
    return fig


def plot_crop_average_yield(df: pd.DataFrame, lang: str = "en") -> go.Figure:
    """Bar chart of average yield (tonnes/hectare) by crop."""
    grouped = (
        df.groupby("Crop", as_index=False)[TARGET_COLUMN]
        .mean()
        .sort_values(TARGET_COLUMN, ascending=False)
    )
    fig = px.bar(
        grouped,
        x="Crop",
        y=TARGET_COLUMN,
        color="Crop",
        color_discrete_sequence=GREEN_PALETTE,
        title=t("chart_crop_avg_yield", lang),
        labels={"Crop": t("crop_label", lang), TARGET_COLUMN: t("avg_yield", lang)},
        text_auto=".2f",
    )
    fig.update_traces(textposition="outside", cliponaxis=False)
    return _style_fig(fig)


def plot_rainfall_vs_yield(df: pd.DataFrame, lang: str = "en") -> go.Figure:
    """Scatter plot showing rainfall versus crop yield colored by crop."""
    sample_df = df.sample(n=min(len(df), 800), random_state=42) if len(df) > 800 else df
    fig = px.scatter(
        sample_df,
        x="Rainfall_mm",
        y=TARGET_COLUMN,
        color="Crop",
        color_discrete_sequence=GREEN_PALETTE,
        opacity=0.72,
        title=t("chart_rainfall_vs_yield", lang),
        labels={"Rainfall_mm": t("rainfall_label", lang), TARGET_COLUMN: "Yield (t/ha)"},
        hover_data=["State", "District", "Irrigation"],
    )
    return _style_fig(fig)


def plot_temperature_vs_yield(df: pd.DataFrame, lang: str = "en") -> go.Figure:
    """Scatter plot showing temperature versus crop yield colored by crop."""
    sample_df = df.sample(n=min(len(df), 800), random_state=42) if len(df) > 800 else df
    fig = px.scatter(
        sample_df,
        x="Temperature_C",
        y=TARGET_COLUMN,
        color="Crop",
        color_discrete_sequence=GREEN_PALETTE,
        opacity=0.72,
        title=t("chart_temp_vs_yield", lang),
        labels={"Temperature_C": t("temperature_label", lang), TARGET_COLUMN: "Yield (t/ha)"},
        hover_data=["Season", "Humidity"],
    )
    return _style_fig(fig)


def plot_soil_ph_distribution(df: pd.DataFrame, lang: str = "en") -> go.Figure:
    """Histogram of Soil pH distribution across dataset records."""
    fig = px.histogram(
        df,
        x="Soil_pH",
        nbins=25,
        color_discrete_sequence=["#2E7D32"],
        title=t("chart_soil_ph_dist", lang),
        labels={"Soil_pH": t("soil_ph_label", lang), "count": "Number of Records"},
    )
    fig.update_layout(yaxis_title="Record Count")
    return _style_fig(fig)


def plot_nutrient_distribution(df: pd.DataFrame, lang: str = "en") -> go.Figure:
    """Box plot comparing Nitrogen, Phosphorus, and Potassium distributions."""
    melted = df[["Nitrogen", "Phosphorus", "Potassium"]].melt(
        var_name="Nutrient", value_name="Level (kg/ha)"
    )
    fig = px.box(
        melted,
        x="Nutrient",
        y="Level (kg/ha)",
        color="Nutrient",
        color_discrete_sequence=["#1B5E20", "#43A047", "#00897B"],
        title=t("chart_nutrient_dist", lang),
    )
    return _style_fig(fig)


def plot_crop_production_comparison(df: pd.DataFrame, lang: str = "en") -> go.Figure:
    """Bar chart comparing estimated total crop production (Yield × Area)."""
    temp = df.copy()
    temp["Total_Production"] = temp[TARGET_COLUMN] * temp["Area_Hectares"]
    grouped = (
        temp.groupby("Crop", as_index=False)["Total_Production"]
        .sum()
        .sort_values("Total_Production", ascending=False)
    )
    fig = px.bar(
        grouped,
        x="Crop",
        y="Total_Production",
        color="Crop",
        color_discrete_sequence=GREEN_PALETTE,
        title=t("chart_crop_production", lang),
        labels={"Crop": t("crop_label", lang), "Total_Production": "Total Production (Tonnes)"},
        text_auto=".0f",
    )
    fig.update_traces(textposition="outside", cliponaxis=False)
    return _style_fig(fig)


def plot_correlation_heatmap(df: pd.DataFrame, lang: str = "en") -> go.Figure:
    """Interactive correlation heatmap for numeric agricultural features and yield."""
    cols = NUMERIC_COLUMNS + [TARGET_COLUMN]
    corr = df[cols].corr(numeric_only=True).round(2)
    fig = px.imshow(
        corr,
        text_auto=True,
        color_continuous_scale="YlGn",
        zmin=-1,
        zmax=1,
        title=t("chart_corr_heatmap", lang),
        aspect="auto",
    )
    return _style_fig(fig, height=440)


def plot_district_yield_analysis(df: pd.DataFrame, top_n: int = 12, lang: str = "en") -> go.Figure:
    """Horizontal bar chart showing top districts by average yield."""
    grouped = (
        df.groupby("District", as_index=False)[TARGET_COLUMN]
        .mean()
        .sort_values(TARGET_COLUMN, ascending=False)
        .head(top_n)
        .sort_values(TARGET_COLUMN, ascending=True)
    )
    fig = px.bar(
        grouped,
        x=TARGET_COLUMN,
        y="District",
        orientation="h",
        color=TARGET_COLUMN,
        color_continuous_scale="Greens",
        title=f"{t('chart_district_yield', lang)} (Top {len(grouped)})",
        labels={TARGET_COLUMN: t("avg_yield", lang), "District": t("district_label", lang)},
        text_auto=".2f",
    )
    return _style_fig(fig, height=420)


def plot_soil_type_analysis(df: pd.DataFrame, lang: str = "en") -> go.Figure:
    """Grouped bar chart of average yield across soil types."""
    grouped = (
        df.groupby("Soil_Type", as_index=False)[TARGET_COLUMN]
        .mean()
        .sort_values(TARGET_COLUMN, ascending=False)
    )
    fig = px.bar(
        grouped,
        x="Soil_Type",
        y=TARGET_COLUMN,
        color="Soil_Type",
        color_discrete_sequence=GREEN_PALETTE,
        title=t("chart_soil_type", lang),
        labels={"Soil_Type": t("soil_type_label", lang), TARGET_COLUMN: t("avg_yield", lang)},
        text_auto=".2f",
    )
    fig.update_traces(textposition="outside", cliponaxis=False)
    return _style_fig(fig)


def plot_crop_distribution(df: pd.DataFrame, lang: str = "en") -> go.Figure:
    """Donut chart showing record counts per crop."""
    counts = df["Crop"].value_counts().reset_index()
    counts.columns = ["Crop", "Records"]
    fig = px.pie(
        counts,
        names="Crop",
        values="Records",
        hole=0.42,
        color_discrete_sequence=GREEN_PALETTE,
        title=t("chart_crop_dist", lang),
    )
    return _style_fig(fig)


def plot_model_comparison(metrics_list: list[dict], lang: str = "en") -> go.Figure:
    """Grouped bar chart comparing MAE, RMSE, and R² across trained models."""
    mdf = pd.DataFrame(metrics_list)
    melted = mdf.melt(id_vars="Model", value_vars=["MAE", "RMSE", "R2"], var_name="Metric", value_name="Score")
    fig = px.bar(
        melted,
        x="Metric",
        y="Score",
        color="Model",
        barmode="group",
        color_discrete_sequence=["#1B5E20", "#2E7D32", "#66BB6A", "#00897B"],
        title=t("chart_model_cmp", lang),
        text_auto=".3f",
    )
    fig.update_traces(textposition="outside", cliponaxis=False)
    return _style_fig(fig)


def plot_feature_importance(feature_importances: list[dict], lang: str = "en") -> go.Figure:
    """Horizontal bar chart of top normalized feature drivers for the selected model."""
    fdf = pd.DataFrame(feature_importances[:10])
    if fdf.empty:
        return _style_fig(go.Figure())
    fdf = fdf.sort_values("Importance", ascending=True)
    fig = px.bar(
        fdf,
        x="Importance",
        y="Feature",
        orientation="h",
        color="Importance",
        color_continuous_scale="Greens",
        title=t("chart_feat_imp", lang),
        text_auto=".3f",
    )
    return _style_fig(fig, height=390)


def plot_what_if_comparison(
    baseline_yield: float, simulated_yield: float, area_hectares: float, lang: str = "en"
) -> go.Figure:
    """Bar chart comparing baseline vs what-if simulated yield."""
    df_cmp = pd.DataFrame(
        [
            {
                "Scenario": t("baseline_est", lang),
                "Yield (t/ha)": baseline_yield,
                "Total Production (t)": round(baseline_yield * area_hectares, 2),
            },
            {
                "Scenario": t("simulated_est", lang),
                "Yield (t/ha)": simulated_yield,
                "Total Production (t)": round(simulated_yield * area_hectares, 2),
            },
        ]
    )
    fig = px.bar(
        df_cmp,
        x="Scenario",
        y="Yield (t/ha)",
        color="Scenario",
        color_discrete_sequence=["#2E7D32", "#00897B"],
        title=t("chart_what_if", lang),
        text_auto=".2f",
    )
    fig.update_traces(textposition="outside", cliponaxis=False)
    return _style_fig(fig, height=360)
