"""ReportLab PDF farming advisory report generator."""

from __future__ import annotations

from datetime import datetime
from io import BytesIO
from typing import Any

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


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
