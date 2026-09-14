# pdf_generator.py — PDF Report Generator for ClauseWise Contract Analysis
import io
from datetime import datetime
from typing import List, Dict, Any
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable


def generate_contract_pdf_report(filename: str, clauses: List[Dict[str, Any]]) -> bytes:
    """
    Generates a professionally formatted PDF report of the ClauseWise contract analysis.
    Returns bytes of the generated PDF file.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()

    # Custom Typography Styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=colors.HexColor('#0F172A'),
        spaceAfter=4
    )

    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        textColor=colors.HexColor('#475569'),
        spaceAfter=15
    )

    h2_style = ParagraphStyle(
        'ClauseHeading',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor('#1E293B'),
        spaceBefore=10,
        spaceAfter=4
    )

    badge_high = ParagraphStyle(
        'BadgeHigh',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        textColor=colors.HexColor('#991B1B'),
    )

    badge_med = ParagraphStyle(
        'BadgeMed',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        textColor=colors.HexColor('#92400E'),
    )

    badge_low = ParagraphStyle(
        'BadgeLow',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        textColor=colors.HexColor('#065F46'),
    )

    section_label_style = ParagraphStyle(
        'SectionLabel',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor('#334155'),
        spaceBefore=4,
        spaceAfter=2
    )

    body_style = ParagraphStyle(
        'BodyTextCustom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=colors.HexColor('#1E293B'),
        spaceAfter=4
    )

    elements = []

    # 1. Header Banner
    elements.append(Paragraph("ClauseWise — Contract Analysis Report", title_style))
    date_str = datetime.now().strftime("%B %d, %Y")
    elements.append(Paragraph(f"<b>Document:</b> {filename} &nbsp;|&nbsp; <b>Generated:</b> {date_str}", subtitle_style))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#0F172A'), spaceAfter=15))

    # 2. Executive Summary Metrics Table
    high_count = sum(1 for c in clauses if c.get("risk_level") == "High")
    med_count = sum(1 for c in clauses if c.get("risk_level") == "Medium")
    low_count = sum(1 for c in clauses if c.get("risk_level") == "Low")

    summary_data = [
        [
            Paragraph("<b>Total Clauses</b>", body_style),
            Paragraph("<b>High Risk Tag</b>", badge_high),
            Paragraph("<b>Medium Risk Tag</b>", badge_med),
            Paragraph("<b>Low Risk Tag</b>", badge_low),
        ],
        [
            Paragraph(f"<b>{len(clauses)}</b>", body_style),
            Paragraph(f"<b>{high_count}</b>", badge_high),
            Paragraph(f"<b>{med_count}</b>", badge_med),
            Paragraph(f"<b>{low_count}</b>", badge_low),
        ]
    ]

    summary_table = Table(summary_data, colWidths=[130, 130, 130, 130])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F8FAFC')),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#CBD5E1')),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E2E8F0')),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    elements.append(summary_table)
    elements.append(Spacer(1, 15))
    elements.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#CBD5E1'), spaceAfter=15))

    # 3. Clause Analysis Details
    elements.append(Paragraph("<b>Detailed Clause Analysis Breakdown</b>", h2_style))
    elements.append(Spacer(1, 8))

    for idx, c in enumerate(clauses, start=1):
        risk = c.get("risk_level", "Low")
        score = c.get("risk_score", 50)
        badge = badge_high if risk == "High" else (badge_med if risk == "Medium" else badge_low)

        title_text = c.get("title") or c.get("header") or f"Clause {idx}"
        label = c.get("label", "General")

        elements.append(Paragraph(f"<b>Clause {idx}: {title_text}</b>", h2_style))
        elements.append(Paragraph(f"<b>Category:</b> {label} &nbsp;|&nbsp; <b>Risk Tag:</b> [{risk} Risk — Score: {score}/100]", badge))
        elements.append(Spacer(1, 4))

        # Original Clause
        elements.append(Paragraph("1. Original Clause Text:", section_label_style))
        orig_text = c.get("text", "")
        elements.append(Paragraph(f"<i>\"{orig_text}\"</i>", body_style))

        # Plain-English Summary
        elements.append(Paragraph("2. Plain-English Summary (Comprehensive):", section_label_style))
        elements.append(Paragraph(c.get("summary", "N/A"), body_style))

        # Risk Rationale & Practical Effect
        elements.append(Paragraph("3. Risk Rationale & Practical Effect:", section_label_style))
        elements.append(Paragraph(f"• <b>Risk Analysis:</b> {c.get('risk_analysis', 'N/A')}", body_style))
        elements.append(Paragraph(f"• <b>Practical Effect:</b> {c.get('effect', 'N/A')}", body_style))

        # Recommendation
        elements.append(Paragraph("4. Actionable Recommendation:", section_label_style))
        elements.append(Paragraph(f"• <b>Recommendation:</b> {c.get('recommendation', 'N/A')}", body_style))

        elements.append(Spacer(1, 6))
        elements.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#E2E8F0'), spaceAfter=10))

    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()
