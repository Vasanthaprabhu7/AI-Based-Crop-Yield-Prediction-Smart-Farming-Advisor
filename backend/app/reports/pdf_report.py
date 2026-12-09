"""ReportLab + Matplotlib PDF advisory report generator with SHAP driver visualization."""

from __future__ import annotations

from io import BytesIO
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def _render_shap_chart(shap_drivers: list[dict[str, Any]]) -> BytesIO | None:
    if not shap_drivers:
        return None
    items = shap_drivers[:8][::-1]
    labels = [
        f"{x['feature'].replace('_', ' ').title()} ({x['display_value']})"
        if x.get("display_value")
        else x["feature"].replace("_", " ").title()
        for x in items
    ]
    vals = [x["shap_value"] for x in items]
    bar_colors = ["#1B5E20" if v >= 0 else "#C62828" for v in vals]

    fig, ax = plt.subplots(figsize=(6.8, 2.7), dpi=160)
    fig.patch.set_facecolor("white")
    ax.barh(labels, vals, color=bar_colors)
    ax.axvline(0, color="#6B7280", linewidth=0.8)
    ax.set_title("Key Factors Driving Yield (Green = Helps Yield, Red = Lowers Yield)", fontsize=9, color="#14452F", fontweight="bold")
    ax.tick_params(axis="both", labelsize=7.5)
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    plt.tight_layout()
    buf = BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return buf


def generate_advisory_pdf(
    farmer_name: str,
    prediction: dict[str, Any],
    fertilizer: dict[str, Any],
    irrigation: dict[str, Any],
    sowing: dict[str, Any],
    alerts: list[dict[str, str]],
    recommendations: list[dict[str, Any]],
) -> bytes:
    """Build complete farmer advisory PDF report including SHAP drivers and prediction interval."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=1.7 * cm, leftMargin=1.7 * cm, topMargin=1.6 * cm, bottomMargin=1.6 * cm)
    styles = getSampleStyleSheet()

    title_st = ParagraphStyle("T", parent=styles["Title"], fontSize=17, textColor=colors.HexColor("#1B5E20"), spaceAfter=4)
    sec_st = ParagraphStyle("S", parent=styles["Heading2"], fontSize=11.5, textColor=colors.HexColor("#14452F"), spaceBefore=8, spaceAfter=4)
    body_st = ParagraphStyle("B", parent=styles["Normal"], fontSize=9.0, leading=12.5, textColor=colors.HexColor("#1F2937"))

    inp = prediction["normalized_inputs"]
    pi = prediction["prediction_interval_90"]

    story: list[Any] = [
        Paragraph("SMART FARM AI — Advisory & Yield Prediction Report", title_st),
        Paragraph(f"Farmer: <b>{farmer_name}</b> | Location: {inp['District']}, {inp['State']} | Date: {prediction['prediction_date']}", body_st),
        Spacer(1, 6),
        Paragraph("1. Yield Prediction Summary", sec_st),
    ]

    sum_tbl = Table(
        [
            ["Metric", "Value"],
            ["Crop & Variety", f"{prediction['crop']} ({prediction['crop_variety']})"],
            ["Land Area", f"{prediction['area_hectares']:.2f} ha"],
            ["Predicted Yield", f"{prediction['predicted_yield_t_ha']:.2f} tonnes/ha"],
            ["Calibrated 90% Interval", f"{pi['low_t_ha']:.2f} - {pi['high_t_ha']:.2f} t/ha ({pi['method']})"],
            ["Estimated Total Production", f"{prediction['total_production_tonnes']:.2f} tonnes"],
            ["Model & Version", f"{prediction['model_used']} ({prediction['model_version']})"],
        ],
        colWidths=[6.2 * cm, 11.2 * cm],
    )
    sum_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1B5E20")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.45, colors.HexColor("#D1D5DB")),
                ("PADDING", (0, 0), (-1, -1), 4.5),
            ]
        )
    )
    story.append(sum_tbl)

    shap_img = _render_shap_chart(prediction.get("shap_drivers", []))
    if shap_img is not None:
        story.append(Paragraph("2. Explainable AI (SHAP Feature Drivers)", sec_st))
        story.append(Image(shap_img, width=16.5 * cm, height=6.2 * cm))

    story.append(Paragraph("3. Soil, Fertilizer, Irrigation & Sowing Guidance", sec_st))
    for tip in fertilizer.get("guidance", []):
        story.append(Paragraph(f"• {tip}", body_st))
    story.append(Paragraph(f"• <b>Irrigation ({irrigation.get('status')}):</b> {' '.join(irrigation.get('suggestions', []))}", body_st))
    story.append(Paragraph(f"• <b>Sowing ({sowing.get('status')}):</b> {sowing.get('message', '')}", body_st))

    story.append(Paragraph("4. Weather Risk Alerts", sec_st))
    for al in alerts:
        story.append(Paragraph(f"• <b>[{al['severity']}] {al['title']}:</b> {al['detail']}", body_st))

    story.append(Paragraph("5. Top Recommended Crops", sec_st))
    rec_rows = [["Crop", "Score", "Recommended Varieties", "Reason"]]
    for r in recommendations[:3]:
        rec_rows.append([r["crop"], f"{r['suitability_score']:.1f}/100", ", ".join(r["recommended_varieties"]), Paragraph(r["reason"], body_st)])
    rec_tbl = Table(rec_rows, colWidths=[2.5 * cm, 2.2 * cm, 4.0 * cm, 8.7 * cm])
    rec_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2E7D32")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D1D5DB")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("PADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    story.extend([rec_tbl, Spacer(1, 8)])
    story.append(Paragraph("<i>Disclaimer: Statistical estimates and general guidelines; verify with local agricultural extension officers.</i>", body_st))

    doc.build(story)
    data = buffer.getvalue()
    buffer.close()
    return data
