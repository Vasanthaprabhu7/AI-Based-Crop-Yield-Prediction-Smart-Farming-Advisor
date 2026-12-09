"""ReportLab PDF generators for farmer advisory reports and complete project documentation."""

from __future__ import annotations

from datetime import datetime
from io import BytesIO
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    HRFlowable,
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from src.config import BASE_DIR, REQUIRED_COLUMNS, TARGET_COLUMN

COMPLETE_PROJECT_PDF_PATH = BASE_DIR / "AI_Based_Crop_Yield_Prediction_Complete_Project.pdf"


def generate_farming_report_pdf(
    prediction_result: dict[str, Any],
    fertilizer_analysis: dict[str, Any],
    irrigation_analysis: dict[str, Any],
    sowing_analysis: dict[str, Any],
    weather_alerts: list[dict[str, str]],
    crop_recommendations: list[dict[str, Any]],
) -> bytes:
    """Generate a formatted PDF farming advisory report and return raw PDF bytes."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=1.8 * cm,
        leftMargin=1.8 * cm,
        topMargin=1.8 * cm,
        bottomMargin=1.8 * cm,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "FarmTitle",
        parent=styles["Title"],
        fontSize=18,
        textColor=colors.HexColor("#1B5E20"),
        spaceAfter=6,
    )
    subtitle_style = ParagraphStyle(
        "FarmSubtitle",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#4B5563"),
        spaceAfter=14,
    )
    section_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=12.5,
        textColor=colors.HexColor("#1B5E20"),
        spaceBefore=10,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "FarmBody",
        parent=styles["Normal"],
        fontSize=9.5,
        leading=13.5,
        textColor=colors.HexColor("#1F2937"),
    )

    inputs = prediction_result.get("inputs", {})
    report_date = prediction_result.get("timestamp") or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    story = [
        Paragraph("SMART FARM AI - Crop Yield & Smart Farming Report", title_style),
        Paragraph(
            f"AI-Based Crop Yield Prediction & Smart Farming Advisor | Generated: {report_date}",
            subtitle_style,
        ),
        Paragraph("1. Prediction Summary (Statistical Estimate)", section_style),
    ]

    summary_data = [
        ["Metric", "Value"],
        ["Selected Crop", str(prediction_result.get("crop", inputs.get("Crop", "N/A")))],
        ["Location (State / District)", f"{inputs.get('State', 'N/A')} / {inputs.get('District', 'N/A')}"],
        ["Land Area", f"{prediction_result.get('area_hectares', inputs.get('Area_Hectares', 0)):.2f} hectares"],
        ["Predicted Yield", f"{prediction_result.get('predicted_yield_t_ha', 0):.2f} tonnes/hectare"],
        ["Estimated Total Production", f"{prediction_result.get('total_production_tonnes', 0):.2f} tonnes"],
        ["Model Used", str(prediction_result.get("model_name", "N/A"))],
    ]
    summary_table = Table(summary_data, colWidths=[6.5 * cm, 10.5 * cm])
    summary_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1B5E20")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9.5),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D1D5DB")),
                ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F9FAFB")),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.extend([summary_table, Spacer(1, 10)])

    story.append(Paragraph("2. Farmer Input Parameters", section_style))
    input_rows = [
        ["Season", str(inputs.get("Season", "")), "Soil Type", str(inputs.get("Soil_Type", ""))],
        ["Soil pH", f"{inputs.get('Soil_pH', '')}", "Nitrogen (kg/ha)", f"{inputs.get('Nitrogen', '')}"],
        ["Phosphorus (kg/ha)", f"{inputs.get('Phosphorus', '')}", "Potassium (kg/ha)", f"{inputs.get('Potassium', '')}"],
        ["Rainfall (mm)", f"{inputs.get('Rainfall_mm', '')}", "Temperature (°C)", f"{inputs.get('Temperature_C', '')}"],
        ["Humidity (%)", f"{inputs.get('Humidity', '')}", "Irrigation Type", str(inputs.get("Irrigation", ""))],
        ["Fertilizer Used", str(inputs.get("Fertilizer_Used", "")), "Sowing Month", str(inputs.get("Sowing_Month", ""))],
    ]
    input_table = Table(input_rows, colWidths=[4.0 * cm, 4.5 * cm, 4.0 * cm, 4.5 * cm])
    input_table.setStyle(
        TableStyle(
            [
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D1D5DB")),
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#ECFDF5")),
                ("BACKGROUND", (2, 0), (2, -1), colors.HexColor("#ECFDF5")),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
                ("PADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.extend([input_table, Spacer(1, 10)])

    story.append(Paragraph("3. Fertilizer & Soil Nutrient Guidance", section_style))
    for tip in fertilizer_analysis.get("guidance", []):
        story.append(Paragraph(f"• {tip}", body_style))

    story.append(Paragraph("4. Irrigation & Sowing Guidance", section_style))
    story.append(
        Paragraph(
            f"• <b>Irrigation Status ({irrigation_analysis.get('status', '')}):</b>",
            body_style,
        )
    )
    for sug in irrigation_analysis.get("suggestions", []):
        story.append(Paragraph(f"&nbsp;&nbsp;- {sug}", body_style))
    story.append(
        Paragraph(
            f"• <b>Sowing Window ({sowing_analysis.get('status', '')}):</b> {sowing_analysis.get('message', '')}",
            body_style,
        )
    )

    story.append(Paragraph("5. Weather Risk Alerts", section_style))
    for alert in weather_alerts:
        story.append(
            Paragraph(
                f"• <b>[{alert.get('severity', 'Info')}] {alert.get('title', '')}:</b> {alert.get('detail', '')}",
                body_style,
            )
        )

    story.append(Paragraph("6. Crop Recommendations (Preliminary Suitability Ranking)", section_style))
    rec_rows = [["Rank", "Crop", "Suitability Score", "Key Suitability Note"]]
    for idx, rec in enumerate(crop_recommendations[:3], start=1):
        rec_rows.append(
            [
                str(idx),
                str(rec.get("crop", "")),
                f"{rec.get('suitability_score', 0):.1f} / 100",
                Paragraph(str(rec.get("reason", "")), body_style),
            ]
        )
    rec_table = Table(rec_rows, colWidths=[1.4 * cm, 2.8 * cm, 3.2 * cm, 9.6 * cm])
    rec_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2E7D32")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D1D5DB")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("PADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.extend([rec_table, Spacer(1, 12)])

    disclaimer = (
        "<b>Disclaimer:</b> Predictions and farming recommendations in this report are statistical "
        "estimates and general decision-support guidelines. When generated using the synthetic "
        "demonstration dataset, results are not validated for real-world farming. Always consult "
        "local agricultural extension services and soil laboratories before making field decisions."
    )
    story.append(Paragraph(disclaimer, subtitle_style))

    doc.build(story)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes


def _render_model_comparison_png(metrics: list[dict[str, Any]]) -> BytesIO:
    """Render a clean Matplotlib chart of MAE, RMSE, and R2 across all evaluated models."""
    mdf = pd.DataFrame(metrics)
    fig, axes = plt.subplots(1, 2, figsize=(8.2, 3.0), dpi=170)
    fig.patch.set_facecolor("white")

    short_names = [m.replace(" Regressor", "").replace(" Regression", "") for m in mdf["Model"]]
    x = range(len(short_names))

    axes[0].bar([i - 0.18 for i in x], mdf["MAE"], width=0.34, label="MAE", color="#2E7D32")
    axes[0].bar([i + 0.18 for i in x], mdf["RMSE"], width=0.34, label="RMSE", color="#81C784")
    axes[0].set_xticks(list(x))
    axes[0].set_xticklabels(short_names, fontsize=8, rotation=12)
    axes[0].set_title("Error Metrics (Lower is Better)", fontsize=9.5, color="#14452F", fontweight="bold")
    axes[0].legend(fontsize=8)
    axes[0].grid(axis="y", linestyle="--", alpha=0.4)

    bars = axes[1].bar(list(x), mdf["R2"], width=0.5, color="#1B5E20")
    axes[1].set_ylim(0, 1.08)
    axes[1].set_xticks(list(x))
    axes[1].set_xticklabels(short_names, fontsize=8, rotation=12)
    axes[1].set_title("R² Score (Higher is Better)", fontsize=9.5, color="#14452F", fontweight="bold")
    axes[1].grid(axis="y", linestyle="--", alpha=0.4)
    for bar, val in zip(bars, mdf["R2"]):
        axes[1].text(bar.get_x() + bar.get_width() / 2, val + 0.02, f"{val:.3f}", ha="center", fontsize=8)

    plt.tight_layout()
    out = BytesIO()
    fig.savefig(out, format="png", bbox_inches="tight")
    plt.close(fig)
    out.seek(0)
    return out


def _render_feature_importance_png(feature_importances: list[dict[str, Any]], model_name: str) -> BytesIO:
    """Render a clean horizontal Matplotlib bar chart of top feature drivers."""
    fdf = pd.DataFrame(feature_importances[:10]).iloc[::-1]
    fig, ax = plt.subplots(figsize=(8.0, 3.1), dpi=170)
    fig.patch.set_facecolor("white")
    ax.barh(fdf["Feature"], fdf["Importance"], color="#2E7D32")
    ax.set_xlabel("Normalized Importance", fontsize=8.5)
    ax.set_title(f"Top Feature Drivers — {model_name}", fontsize=9.5, color="#14452F", fontweight="bold")
    ax.tick_params(axis="both", labelsize=8)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    plt.tight_layout()
    out = BytesIO()
    fig.savefig(out, format="png", bbox_inches="tight")
    plt.close(fig)
    out.seek(0)
    return out


def _draw_project_footer(canvas, doc) -> None:
    """Draw matching footer on every page of the complete project PDF."""
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#D1D5DB"))
    canvas.setLineWidth(0.5)
    canvas.line(1.8 * cm, 1.45 * cm, A4[0] - 1.8 * cm, 1.45 * cm)
    canvas.setFont("Helvetica", 8.5)
    canvas.setFillColor(colors.HexColor("#6B7280"))
    canvas.drawString(1.8 * cm, 1.0 * cm, "AI-Based Crop Yield Prediction & Smart Farming Advisor")
    canvas.drawRightString(A4[0] - 1.8 * cm, 1.0 * cm, f"Page {doc.page}")
    canvas.restoreState()


def generate_complete_project_pdf(
    bundle: dict[str, Any],
    df: pd.DataFrame,
    output_path: Path | None = COMPLETE_PROJECT_PDF_PATH,
) -> bytes:
    """Generate a complete multi-page project specification and implementation report PDF."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=1.8 * cm,
        leftMargin=1.8 * cm,
        topMargin=1.8 * cm,
        bottomMargin=2.1 * cm,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "ProjTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=17.5,
        leading=22,
        textColor=colors.HexColor("#111827"),
        alignment=0,
        spaceAfter=6,
    )
    meta_style = ParagraphStyle(
        "ProjMeta",
        parent=styles["Normal"],
        fontSize=9.5,
        leading=14,
        textColor=colors.HexColor("#374151"),
        spaceAfter=4,
    )
    sec_style = ParagraphStyle(
        "ProjSection",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=12.5,
        textColor=colors.HexColor("#14452F"),
        spaceBefore=11,
        spaceAfter=5,
    )
    sub_style = ParagraphStyle(
        "ProjSub",
        parent=styles["Heading3"],
        fontName="Helvetica-Bold",
        fontSize=10.5,
        textColor=colors.HexColor("#1F2937"),
        spaceBefore=6,
        spaceAfter=3,
    )
    body_style = ParagraphStyle(
        "ProjBody",
        parent=styles["Normal"],
        fontSize=9.3,
        leading=13.5,
        textColor=colors.HexColor("#1F2937"),
        spaceAfter=3,
    )
    bullet_style = ParagraphStyle(
        "ProjBullet",
        parent=body_style,
        leftIndent=14,
        bulletIndent=4,
    )

    cell_style = ParagraphStyle(
        "ProjTableCell",
        parent=body_style,
        fontSize=8.5,
        leading=11.5,
        spaceAfter=0,
    )
    cell_bold_style = ParagraphStyle(
        "ProjTableCellBold",
        parent=cell_style,
        fontName="Helvetica-Bold",
    )

    ds_info = bundle.get("dataset_info", {})
    metrics = bundle.get("metrics", [])
    feat_imp = bundle.get("feature_importances", [])
    best_model = bundle.get("best_model_name", "N/A")
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M")

    def _tbl(data: list[list[Any]], widths: list[float], header_bg: str = "#1B5E20") -> Table:
        wrapped: list[list[Any]] = [data[0]]
        for row in data[1:]:
            wrapped.append(
                [
                    Paragraph(str(val), cell_bold_style if idx == 0 else cell_style)
                    if not isinstance(val, Paragraph)
                    else val
                    for idx, val in enumerate(row)
                ]
            )
        t = Table(wrapped, colWidths=widths, repeatRows=1)
        t.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(header_bg)),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, 0), 8.8),
                    ("GRID", (0, 0), (-1, -1), 0.45, colors.HexColor("#D1D5DB")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("PADDING", (0, 0), (-1, -1), 4),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FBF9")]),
                ]
            )
        )
        return t

    story: list[Any] = [
        Paragraph("Project Title: AI-Based Crop Yield Prediction & Smart Farming Advisor", title_style),
        Paragraph("<b>Application Name:</b> SMART FARM AI", meta_style),
        Paragraph(
            f"<b>Project Type:</b> AI + Machine Learning + Agricultural Analytics + Decision Support Platform &nbsp;|&nbsp; <b>Generated:</b> {generated_at}",
            meta_style,
        ),
        HRFlowable(width="100%", thickness=1, color=colors.HexColor("#2E7D32"), spaceAfter=8),
        Paragraph("■ Objective", sec_style),
        Paragraph(
            "Build an end-to-end AI web application that estimates crop yield (tonnes/hectare) and total production "
            "from soil properties, weather conditions, and agricultural inputs, while offering transparent crop recommendations, "
            "NPK fertilizer guidance, irrigation advice, sowing-window checks, weather risk alerts, interactive What-If "
            "simulations, and downloadable ReportLab PDF reports in an accessible English/Tamil interface.",
            body_style,
        ),
        Paragraph("■ Implemented Functional Modules", sec_style),
        Paragraph("<b>1. Data Collection, Upload & Preprocessing</b>", sub_style),
        Paragraph("• 17-column agricultural schema supporting external CSV upload, validation, and sample CSV export.", bullet_style),
        Paragraph("• Automated duplicate removal, missing-value imputation (median / mode), and IQR + domain outlier capping.", bullet_style),
        Paragraph("• Leak-free Scikit-learn ColumnTransformer (StandardScaler + OneHotEncoder) inside model Pipelines with reproducible 80/20 train/test split.", bullet_style),
        Paragraph("<b>2. Multi-Model Yield Prediction Engine</b>", sub_style),
        Paragraph("• Trains and compares Ridge Regression (baseline), Random Forest Regressor, Gradient Boosting Regressor, and XGBoost Regressor.", bullet_style),
        Paragraph("• Evaluates models with MAE, RMSE, and R², automatically selects and persists the best Pipeline via Joblib.", bullet_style),
        Paragraph("• Extracts normalized feature importance drivers for model explainability and logs predictions optionally to SQLite.", bullet_style),
        Paragraph("<b>3. Smart Farming Advisor & Crop Recommendation</b>", sub_style),
        Paragraph("• Dataset-grounded crop suitability ranking (0–100) with soil, rainfall, and temperature explanations.", bullet_style),
        Paragraph("• NPK & Soil pH fertilizer guidance, crop water-demand irrigation advice, sowing-window validation, and weather risk alerts.", bullet_style),
        Paragraph("• Live What-If Yield Simulator comparing baseline vs modified rainfall, NPK, fertilizer, irrigation, and sowing month.", bullet_style),
        Paragraph("<b>4. Multilingual Dashboards & PDF Reporting</b>", sub_style),
        Paragraph("• Six-page Streamlit dashboard with forced green-and-white light theme and live English / Tamil translation toggle.", bullet_style),
        Paragraph("• Interactive multi-filter Plotly EDA charts (State, District, Crop, Season) and ReportLab PDF advisory downloads.", bullet_style),
        PageBreak(),
        Paragraph("■ Technical Stack (Implemented)", sec_style),
    ]

    stack_rows = [
        ["Layer", "Implemented Tools & Libraries"],
        ["Frontend & UI", "Streamlit (Multipage st.navigation), Custom Green/White CSS, English/Tamil i18n, Plotly"],
        ["Backend & Storage", "Python 3.14, Modular src/ architecture, CSV datasets, SQLite prediction history log"],
        ["ML & Explainability", "Pandas, NumPy, Scikit-learn (Ridge, Random Forest, Gradient Boosting, Pipeline), XGBoost, Feature Importances"],
        ["Model Persistence", "Joblib (saves ColumnTransformer + best fitted regressor + dataset metadata)"],
        ["Reporting & Charts", "ReportLab (PDF generation), Plotly (interactive web charts), Matplotlib (report figures)"],
        ["Testing & Quality", "Pytest (automated test suite across preprocessing, ML training, validation, advisory, charts, PDF)"],
    ]
    story.append(_tbl(stack_rows, [4.5 * cm, 12.9 * cm]))

    story.append(Paragraph("■ Dataset Schema & Transparency", sec_style))
    story.append(
        Paragraph(
            f"<b>Active Dataset Source:</b> {'Synthetic Demonstration Dataset (not real agricultural survey data)' if ds_info.get('is_synthetic', True) else 'User-Uploaded External CSV'} "
            f"| <b>Cleaned Rows:</b> {len(df):,} (Train: {ds_info.get('train_rows', 0):,}, Test: {ds_info.get('test_rows', 0):,}) "
            f"| <b>Crops:</b> {df['Crop'].nunique()} | <b>States:</b> {df['State'].nunique()} | <b>Avg Yield:</b> {df[TARGET_COLUMN].mean():.2f} t/ha",
            body_style,
        )
    )
    story.append(
        Paragraph(
            f"<b>Required Columns ({len(REQUIRED_COLUMNS)}):</b> {', '.join(REQUIRED_COLUMNS)}",
            body_style,
        )
    )

    story.append(Paragraph("■ Yield Prediction Models & Evaluation Results", sec_style))
    eval_rows = [["Model", "MAE", "RMSE", "R²", "Status"]]
    for row in metrics:
        status = "Selected Best Model" if row["Model"] == best_model else "Evaluated"
        eval_rows.append([row["Model"], f"{row['MAE']:.4f}", f"{row['RMSE']:.4f}", f"{row['R2']:.4f}", status])
    story.append(_tbl(eval_rows, [5.6 * cm, 2.5 * cm, 2.5 * cm, 2.3 * cm, 4.5 * cm]))
    story.append(Spacer(1, 8))

    if metrics:
        cmp_png = _render_model_comparison_png(metrics)
        story.append(Image(cmp_png, width=16.8 * cm, height=6.1 * cm))

    if feat_imp:
        story.append(PageBreak())
        story.append(Paragraph("■ Model Explainability — Top Feature Drivers", sec_style))
        story.append(
            Paragraph(
                f"The chart and table below show the normalized importance weights extracted from the selected pipeline (<b>{best_model}</b>):",
                body_style,
            )
        )
        imp_png = _render_feature_importance_png(feat_imp, best_model)
        story.append(Image(imp_png, width=16.2 * cm, height=5.5 * cm))
        story.append(Spacer(1, 4))
        imp_rows = [["Rank", "Encoded Feature", "Normalized Importance"]]
        for idx, item in enumerate(feat_imp[:6], start=1):
            imp_rows.append([str(idx), str(item["Feature"]), f"{item['Importance']:.4f}"])
        story.append(_tbl(imp_rows, [2.0 * cm, 10.4 * cm, 5.0 * cm]))

    story.append(Paragraph("■ Project Folder Structure & Verification", sec_style))
    struct_rows = [
        ["Path", "Purpose"],
        ["app.py", "Main Streamlit Dashboard, English/Tamil toggle, CSV uploader, model comparison"],
        ["pages/1_Crop_Prediction.py", "16-input yield prediction form, Total Production calculation, PDF export"],
        ["pages/2_Crop_Recommendation.py", "Transparent suitability scoring (0-100) and top crop alternatives"],
        ["pages/3_Smart_Farming_Advisor.py", "Fertilizer, irrigation, sowing, weather alerts, What-If simulator, PDF export"],
        ["pages/4_Analytics_Dashboard.py", "Multi-filter interactive Plotly EDA dashboard"],
        ["pages/5_About_Project.py", "System architecture, model details, and complete project PDF download"],
        ["src/*.py", "Modular preprocessing, 4-model training, prediction/SQLite, recommendations, charts, PDFs"],
        ["tests/test_prediction.py", "Automated pytest suite covering data, ML, predictions, advisory, charts, PDFs"],
    ]
    story.append(_tbl(struct_rows, [5.8 * cm, 11.6 * cm]))
    story.append(Spacer(1, 4))

    story.append(Paragraph("■ Commands to Run Locally", sec_style))
    story.append(Paragraph("• Install dependencies: <font name='Courier'>pip install -r requirements.txt</font>", bullet_style))
    story.append(Paragraph("• Train & evaluate all 4 models: <font name='Courier'>python -m src.train_model</font>", bullet_style))
    story.append(Paragraph("• Launch web application: <font name='Courier'>python -m streamlit run app.py</font>", bullet_style))
    story.append(Paragraph("• Run automated tests: <font name='Courier'>python -m pytest -v</font>", bullet_style))
    story.append(Spacer(1, 4))

    story.append(
        Paragraph(
            "<b>Transparency Notice:</b> Unless replaced by a verified external CSV upload, the default dataset is synthetic "
            "and intended solely for educational demonstration. Do not treat synthetic-data estimates as field-validated agronomic advice.",
            meta_style,
        )
    )

    doc.build(story, onFirstPage=_draw_project_footer, onLaterPages=_draw_project_footer)
    pdf_bytes = buffer.getvalue()
    buffer.close()

    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(pdf_bytes)

    return pdf_bytes
