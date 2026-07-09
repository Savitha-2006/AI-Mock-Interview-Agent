"""
PDF report generation using ReportLab.
"""

import os
import json
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak,
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.graphics.shapes import Drawing, Rect, String
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics import renderPDF


# ── Custom colours ─────────────────────────────────────────────────────────────
PRIMARY    = colors.HexColor("#6C63FF")
SECONDARY  = colors.HexColor("#4ECDC4")
ACCENT     = colors.HexColor("#FF6B6B")
SUCCESS    = colors.HexColor("#51CF66")
WARNING    = colors.HexColor("#FFD43B")
BG_DARK    = colors.HexColor("#1A1A2E")
BG_LIGHT   = colors.HexColor("#F0F0FF")
TEXT_DARK  = colors.HexColor("#1A1A2E")
TEXT_LIGHT = colors.HexColor("#FFFFFF")
GRAY       = colors.HexColor("#888888")


def _get_styles():
    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        "Title1",
        parent=styles["Heading1"],
        fontSize=26,
        textColor=PRIMARY,
        spaceAfter=6,
        spaceBefore=6,
        alignment=TA_CENTER,
        fontName="Helvetica-Bold",
    ))
    styles.add(ParagraphStyle(
        "SubTitle",
        parent=styles["Normal"],
        fontSize=12,
        textColor=GRAY,
        spaceAfter=4,
        alignment=TA_CENTER,
    ))
    styles.add(ParagraphStyle(
        "SectionHead",
        parent=styles["Heading2"],
        fontSize=14,
        textColor=PRIMARY,
        spaceBefore=14,
        spaceAfter=6,
        fontName="Helvetica-Bold",
        borderPad=4,
    ))
    styles.add(ParagraphStyle(
        "BodyText2",
        parent=styles["Normal"],
        fontSize=10,
        textColor=TEXT_DARK,
        spaceAfter=4,
        leading=15,
    ))
    styles.add(ParagraphStyle(
        "Bullet2",
        parent=styles["Normal"],
        fontSize=10,
        textColor=TEXT_DARK,
        spaceAfter=3,
        leftIndent=16,
        bulletIndent=6,
        leading=14,
    ))
    styles.add(ParagraphStyle(
        "ScoreLabel",
        parent=styles["Normal"],
        fontSize=9,
        textColor=GRAY,
        spaceAfter=2,
        alignment=TA_CENTER,
    ))
    styles.add(ParagraphStyle(
        "Highlight",
        parent=styles["Normal"],
        fontSize=11,
        textColor=PRIMARY,
        spaceAfter=6,
        fontName="Helvetica-Bold",
    ))
    return styles


def _score_color(score: float):
    if score >= 7:  return SUCCESS
    if score >= 5:  return WARNING
    return ACCENT


def _score_bar_table(label: str, score: float, max_val: float = 10):
    """Return a mini table row showing label + coloured score bar."""
    pct   = score / max_val
    color = _score_color(score)
    bar_w = 120

    bar = Drawing(bar_w + 20, 14)
    # background
    bar.add(Rect(0, 3, bar_w, 8, fillColor=colors.HexColor("#E0E0E0"), strokeColor=None))
    # filled portion
    bar.add(Rect(0, 3, bar_w * pct, 8, fillColor=color, strokeColor=None))

    data = [[
        Paragraph(label, ParagraphStyle("bl", fontSize=9, textColor=TEXT_DARK, leading=12)),
        bar,
        Paragraph(f"<b>{score:.1f}/10</b>",
                  ParagraphStyle("sc", fontSize=9, textColor=color,
                                 alignment=TA_RIGHT, leading=12)),
    ]]
    t = Table(data, colWidths=[130, 140, 55])
    t.setStyle(TableStyle([
        ("VALIGN",    (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING",  (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 4),
    ]))
    return t


def generate_pdf_report(
    user: dict,
    interview: dict,
    report: dict,
    scores: list,
    output_path: str = None,
) -> str:
    """Generate a professional PDF report and return the file path."""
    if output_path is None:
        os.makedirs("reports", exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = f"reports/interview_report_{user['id']}_{ts}.pdf"

    doc    = SimpleDocTemplate(output_path, pagesize=A4,
                               topMargin=1.5*cm, bottomMargin=1.5*cm,
                               leftMargin=2*cm, rightMargin=2*cm)
    styles = _get_styles()
    story  = []

    # ── Header ────────────────────────────────────────────────────────────────
    story.append(Paragraph("🤖 AI Mock Interview Agent", styles["Title1"]))
    story.append(Paragraph("Performance Evaluation Report", styles["SubTitle"]))
    story.append(HRFlowable(width="100%", thickness=2, color=PRIMARY, spaceAfter=12))

    # ── Candidate info ─────────────────────────────────────────────────────────
    story.append(Paragraph("Candidate Information", styles["SectionHead"]))
    info_data = [
        ["Name",             user.get("name", "—"),
         "Interview Type",   interview.get("interview_type", "—")],
        ["Email",            user.get("email", "—"),
         "Difficulty",       interview.get("difficulty", "—")],
        ["Target Role",      user.get("target_role", "—"),
         "Date",             interview.get("started_at", "—")[:10]],
        ["Experience",       user.get("experience", "—"),
         "Questions",        str(interview.get("num_questions", "—"))],
    ]
    info_table = Table(info_data, colWidths=[90, 140, 110, 130])
    info_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), BG_LIGHT),
        ("BACKGROUND", (2, 0), (2, -1), BG_LIGHT),
        ("TEXTCOLOR",  (0, 0), (0, -1), PRIMARY),
        ("TEXTCOLOR",  (2, 0), (2, -1), PRIMARY),
        ("FONTNAME",   (0, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE",   (0, 0), (-1, -1), 9),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [colors.white, colors.HexColor("#F8F8FF")]),
        ("GRID",       (0, 0), (-1, -1), 0.5, colors.HexColor("#DDDDDD")),
        ("PADDING",    (0, 0), (-1, -1), 6),
        ("VALIGN",     (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 12))

    # ── Score summary ─────────────────────────────────────────────────────────
    story.append(Paragraph("Score Summary", styles["SectionHead"]))

    overall = report.get("overall_score", 0)
    oc = _score_color(overall)

    summary_data = [[
        Paragraph(f"<b>{overall:.1f}</b>", ParagraphStyle(
            "big", fontSize=36, textColor=oc, alignment=TA_CENTER, leading=40)),
        Paragraph("out of 10", ParagraphStyle(
            "sm", fontSize=11, textColor=GRAY, alignment=TA_CENTER)),
        "",
    ]]
    scores_breakdown = [
        ("Overall Score",       report.get("overall_score", 0)),
        ("Technical Score",     report.get("technical_score", 0)),
        ("HR / Communication",  report.get("hr_score", report.get("communication_score", 0))),
        ("Confidence",          report.get("confidence", report.get("confidence_score", 0))),
        ("Problem Solving",     report.get("problem_solving", 0)),
    ]

    for label, val in scores_breakdown:
        story.append(_score_bar_table(label, val))
    story.append(Spacer(1, 12))

    # ── Executive summary ─────────────────────────────────────────────────────
    if report.get("summary"):
        story.append(Paragraph("Executive Summary", styles["SectionHead"]))
        story.append(Paragraph(report["summary"], styles["BodyText2"]))
        story.append(Spacer(1, 8))

    # ── Strengths ─────────────────────────────────────────────────────────────
    strengths = report.get("strengths", [])
    if isinstance(strengths, str):
        try: strengths = json.loads(strengths)
        except: strengths = [strengths]

    if strengths:
        story.append(Paragraph("✅ Strengths", styles["SectionHead"]))
        for s in strengths:
            story.append(Paragraph(f"• {s}", styles["Bullet2"]))
        story.append(Spacer(1, 8))

    # ── Weaknesses ────────────────────────────────────────────────────────────
    weaknesses = report.get("weaknesses", [])
    if isinstance(weaknesses, str):
        try: weaknesses = json.loads(weaknesses)
        except: weaknesses = [weaknesses]

    if weaknesses:
        story.append(Paragraph("⚠️ Areas for Improvement", styles["SectionHead"]))
        for w in weaknesses:
            story.append(Paragraph(f"• {w}", styles["Bullet2"]))
        story.append(Spacer(1, 8))

    # ── Improvement plan ──────────────────────────────────────────────────────
    if report.get("improvement_plan"):
        story.append(Paragraph("📋 Improvement Plan", styles["SectionHead"]))
        story.append(Paragraph(report["improvement_plan"], styles["BodyText2"]))
        story.append(Spacer(1, 8))

    # ── Recommended resources ─────────────────────────────────────────────────
    resources = report.get("recommended_resources", [])
    if isinstance(resources, str):
        try: resources = json.loads(resources)
        except: resources = []

    if resources:
        story.append(Paragraph("📚 Recommended Resources", styles["SectionHead"]))
        for r in resources:
            if isinstance(r, dict):
                story.append(Paragraph(
                    f"• <b>{r.get('title', '')}</b> ({r.get('type', '')}) — {r.get('description', '')}",
                    styles["Bullet2"]
                ))
        story.append(Spacer(1, 8))

    # ── Per-question breakdown ────────────────────────────────────────────────
    if scores:
        story.append(PageBreak())
        story.append(Paragraph("Question-wise Breakdown", styles["SectionHead"]))

        q_data = [["#", "Score", "Technical", "Comm.", "Confidence", "Grammar"]]
        for i, s in enumerate(scores, 1):
            q_data.append([
                str(i),
                f"{s.get('overall_score', 0):.1f}",
                f"{s.get('technical_score', 0):.1f}",
                f"{s.get('communication_score', 0):.1f}",
                f"{s.get('confidence_score', 0):.1f}",
                f"{s.get('grammar_score', 0):.1f}",
            ])

        q_table = Table(q_data, colWidths=[25, 55, 75, 75, 75, 60])
        q_table.setStyle(TableStyle([
            ("BACKGROUND",  (0, 0), (-1, 0),  PRIMARY),
            ("TEXTCOLOR",   (0, 0), (-1, 0),  colors.white),
            ("FONTNAME",    (0, 0), (-1, 0),  "Helvetica-Bold"),
            ("FONTSIZE",    (0, 0), (-1, -1), 9),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, colors.HexColor("#F8F8FF")]),
            ("GRID",        (0, 0), (-1, -1), 0.5, colors.HexColor("#DDDDDD")),
            ("ALIGN",       (0, 0), (-1, -1), "CENTER"),
            ("VALIGN",      (0, 0), (-1, -1), "MIDDLE"),
            ("PADDING",     (0, 0), (-1, -1), 6),
        ]))
        story.append(q_table)
        story.append(Spacer(1, 12))

    # ── Motivational footer ───────────────────────────────────────────────────
    story.append(HRFlowable(width="100%", thickness=1, color=PRIMARY, spaceAfter=8))
    msg = report.get("motivational_message", "Keep practising — you're on the right track!")
    story.append(Paragraph(f"<i>{msg}</i>", ParagraphStyle(
        "motivate", fontSize=10, textColor=PRIMARY,
        alignment=TA_CENTER, leading=14)))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        f"Generated by AI Mock Interview Agent · {datetime.now().strftime('%d %B %Y')}",
        ParagraphStyle("footer", fontSize=8, textColor=GRAY, alignment=TA_CENTER)
    ))

    doc.build(story)
    return output_path
