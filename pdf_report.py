
import io
from datetime import datetime
import os
import arabic_reshaper
from bidi.algorithm import get_display
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from PIL import Image
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Image as PDFImage,
    Table,
    TableStyle,
    HRFlowable
)


# -----------------------------------------
# FONT REGISTRATION
# -----------------------------------------

FONT_DIR = os.path.join(os.path.dirname(__file__), "fonts")

if "NotoSans" not in pdfmetrics.getRegisteredFontNames():
    pdfmetrics.registerFont(
        TTFont("NotoSans", os.path.join(FONT_DIR, "NotoSans-Regular.ttf"))
    )

if "NotoSans-Bold" not in pdfmetrics.getRegisteredFontNames():
    pdfmetrics.registerFont(
        TTFont("NotoSans-Bold", os.path.join(FONT_DIR, "NotoSans-Bold.ttf"))
    )

if "NotoSansArabic" not in pdfmetrics.getRegisteredFontNames():
    pdfmetrics.registerFont(
        TTFont("NotoSansArabic", os.path.join(FONT_DIR, "NotoSansArabic-Regular.ttf"))
    )

if "NotoSansArabic-Bold" not in pdfmetrics.getRegisteredFontNames():
    pdfmetrics.registerFont(
        TTFont("NotoSansArabic-Bold", os.path.join(FONT_DIR, "NotoSansArabic-Bold.ttf"))
    )

pdfmetrics.registerFontFamily(
    "NotoSans",
    normal="NotoSans",
    bold="NotoSans-Bold",
    italic="NotoSans",
    boldItalic="NotoSans-Bold"
)

pdfmetrics.registerFontFamily(
    "NotoSansArabic",
    normal="NotoSansArabic",
    bold="NotoSansArabic-Bold",
    italic="NotoSansArabic",
    boldItalic="NotoSansArabic-Bold"
)
def shape_arabic(text):

    """Shape Arabic letters and apply right-to-left display order."""
    if not text:
        return ""

    reshaped_text = arabic_reshaper.reshape(str(text))
    return get_display(reshaped_text)
def create_inspection_pdf(
    language,
    location,
    activity,
    participants,
    weather,
    original_image,
    annotated_image,
    findings,
    overall_notes,
    limitations
):
    """Create a downloadable ScoutSafe AI inspection report."""

    translations = {
        "en": {
            "title": "Campsite Safety Inspection",
            "subtitle": "Intelligent Field Safety Assistant for Scouting",
            "date": "Inspection date",
            "location": "Camp location",
            "activity": "Activity",
            "participants": "Number of Scouts",
            "weather": "Weather",
            "summary": "Risk Summary",
            "high": "High risk",
            "medium": "Medium risk",
            "low": "Low risk",
            "findings": "Identified Hazards",
            "evidence": "Visible evidence",
            "recommendation": "Recommended action",
            "confidence": "AI confidence",
            "observations": "General Observations",
            "limitations": "Analysis Limitations",
            "original": "Original Photograph",
            "annotated": "AI-Annotated Photograph",
            "none": "No hazards were identified by the AI. This does not mean the campsite is safe.",
            "disclaimer": "IMPORTANT: AI-generated findings are preliminary. A qualified human leader must inspect the campsite and verify every finding. This report does not certify campsite safety.",
            "footer": "ScoutSafe AI | Version 0.4"
        },
        "ro": {
            "title": "Raport de inspecție a taberei",
            "subtitle": "Asistent inteligent pentru siguranța cercetășiei",
            "date": "Data inspecției",
            "location": "Locația taberei",
            "activity": "Activitate",
            "participants": "Numărul cercetașilor",
            "weather": "Vremea",
            "summary": "Rezumatul riscurilor",
            "high": "Risc ridicat",
            "medium": "Risc mediu",
            "low": "Risc scăzut",
            "findings": "Pericole identificate",
            "evidence": "Dovezi vizibile",
            "recommendation": "Acțiune recomandată",
            "confidence": "Încrederea AI",
            "observations": "Observații generale",
            "limitations": "Limitările analizei",
            "original": "Fotografia originală",
            "annotated": "Fotografie adnotată de AI",
            "none": "AI-ul nu a identificat pericole. Aceasta nu înseamnă că tabăra este sigură.",
            "disclaimer": "IMPORTANT: Rezultatele generate de AI sunt preliminare. Un lider calificat trebuie să inspecteze tabăra și să verifice fiecare constatare. Acest raport nu certifică siguranța taberei.",
            "footer": "ScoutSafe AI | Versiunea 0.4"
        },
        "ar": {
            "title": "تقرير فحص سلامة المخيم",
            "subtitle": "مساعد ذكي للسلامة في الكشافة",
            "date": "تاريخ الفحص",
            "location": "موقع المخيم",
            "activity": "النشاط",
            "participants": "عدد الكشافة",
            "weather": "الطقس",
            "summary": "ملخص المخاطر",
            "high": "مخاطر عالية",
            "medium": "مخاطر متوسطة",
            "low": "مخاطر منخفضة",
            "findings": "المخاطر المحددة",
            "evidence": "الأدلة المرئية",
            "recommendation": "الإجراء الموصى به",
            "confidence": "ثقة الذكاء الاصطناعي",
            "observations": "ملاحظات عامة",
            "limitations": "حدود التحليل",
            "original": "الصورة الأصلية",
            "annotated": "الصورة مع علامات الذكاء الاصطناعي",
            "none": "لم يتم تحديد مخاطر بواسطة الذكاء الاصطناعي. هذا لا يعني أن المخيم آمن.",
            "disclaimer": "هام: النتائج أولية ويجب على قائد مؤهل فحص المخيم والتحقق من كل نتيجة. هذا التقرير لا يضمن سلامة المخيم.",
            "footer": "ScoutSafe AI | الإصدار 0.4"
        },
        "fr": {
            "title": "Rapport d'inspection du camp",
            "subtitle": "Assistant intelligent de sécurité pour le scoutisme",
            "date": "Date de l'inspection",
            "location": "Emplacement du camp",
            "activity": "Activité",
            "participants": "Nombre de scouts",
            "weather": "Météo",
            "summary": "Résumé des risques",
            "high": "Risque élevé",
            "medium": "Risque moyen",
            "low": "Risque faible",
            "findings": "Dangers identifiés",
            "evidence": "Preuves visibles",
            "recommendation": "Action recommandée",
            "confidence": "Confiance de l'IA",
            "observations": "Observations générales",
            "limitations": "Limites de l'analyse",
            "original": "Photographie originale",
            "annotated": "Photographie annotée par l'IA",
            "none": "Aucun danger identifié par l'IA. Cela ne signifie pas que le camp est sûr.",
            "disclaimer": "IMPORTANT : Les résultats sont préliminaires. Un responsable qualifié doit inspecter le camp et vérifier chaque constatation. Ce rapport ne certifie pas la sécurité du camp.",
            "footer": "ScoutSafe AI | Version 0.4"
        },
        "es": {
            "title": "Informe de inspección del campamento",
            "subtitle": "Asistente inteligente de seguridad para el escultismo",
            "date": "Fecha de inspección",
            "location": "Ubicación del campamento",
            "activity": "Actividad",
            "participants": "Número de scouts",
            "weather": "Clima",
            "summary": "Resumen de riesgos",
            "high": "Riesgo alto",
            "medium": "Riesgo medio",
            "low": "Riesgo bajo",
            "findings": "Peligros identificados",
            "evidence": "Evidencia visible",
            "recommendation": "Acción recomendada",
            "confidence": "Confianza de la IA",
            "observations": "Observaciones generales",
            "limitations": "Limitaciones del análisis",
            "original": "Fotografía original",
            "annotated": "Fotografía anotada por IA",
            "none": "La IA no identificó peligros. Esto no significa que el campamento sea seguro.",
            "disclaimer": "IMPORTANTE: Los resultados son preliminares. Un líder cualificado debe inspeccionar el campamento y verificar cada hallazgo. Este informe no certifica la seguridad del campamento.",
            "footer": "ScoutSafe AI | Versión 0.4"
        }
    }

    t = translations.get(language, translations["en"])

    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="ReportTitle",
        parent=styles["Title"],
        fontName="NotoSans-Bold",
        fontSize=21,
        leading=26,
        textColor=colors.HexColor("#174A35"),
        alignment=TA_CENTER,
        spaceAfter=8
    ))

    styles.add(ParagraphStyle(
        name="Section",
        parent=styles["Heading2"],
        fontName="NotoSans-Bold",
        fontSize=14,
        leading=18,
        textColor=colors.HexColor("#174A35"),
        spaceBefore=12,
        spaceAfter=7
    ))

    styles.add(ParagraphStyle(
        name="BodyCustom",
        parent=styles["BodyText"],
        fontName="NotoSans",
        fontSize=9,
        leading=13,
        spaceAfter=5
    ))
        # Arabic right-to-left styles
    styles.add(ParagraphStyle(
        name="ArabicTitle",
        parent=styles["Title"],
        fontName="NotoSansArabic-Bold",
        fontSize=21,
        leading=28,
        alignment=TA_RIGHT,
        spaceAfter=8
    ))

    styles.add(ParagraphStyle(
        name="ArabicSection",
        parent=styles["Heading2"],
        fontName="NotoSansArabic-Bold",
        fontSize=14,
        leading=22,
        alignment=TA_RIGHT,
        spaceBefore=12,
        spaceAfter=7
    ))

    styles.add(ParagraphStyle(
        name="ArabicBody",
        parent=styles["BodyText"],
        fontName="NotoSansArabic",
        fontSize=10,
        leading=18,
        alignment=TA_RIGHT,
        spaceAfter=6
    ))

    story = []

    if language == "ar":
        story.append(Paragraph(
            "ScoutSafe AI",
            styles["ReportTitle"]
        ))

        story.append(Paragraph(
            shape_arabic(t["title"]),
            styles["ArabicSection"]
        ))

        story.append(Paragraph(
            shape_arabic(t["subtitle"]),
            styles["ArabicBody"]
        ))
    else:
        story.append(Paragraph(
            "🏕️ ScoutSafe AI",
            styles["ReportTitle"]
        ))

        story.append(Paragraph(
            t["title"],
            styles["Section"]
        ))

        story.append(Paragraph(
            t["subtitle"],
            styles["BodyCustom"]
        ))

    story.append(Spacer(1, 12))

    story.append(HRFlowable(
        width="100%",
        color=colors.HexColor("#174A35")
    ))

    story.append(Spacer(1, 12))

    now = datetime.now().strftime("%Y-%m-%d %H:%M")


    details = [
        [t["date"], now],
        [t["location"], location or "—"],
        [t["activity"], activity],
        [t["participants"], str(participants)],
        [t["weather"], weather]
    ]

    if language == "ar":
        details = [
            [shape_arabic(str(value)) for value in row[::-1]]
            for row in details
        ]
        table = Table(details, colWidths=[110 * mm, 48 * mm])
        label_column = 1
        table_font = "NotoSansArabic"
        table_alignment = "RIGHT"
    else:
        table = Table(details, colWidths=[48 * mm, 110 * mm])
        label_column = 0
        table_font = "NotoSans"
        table_alignment = "LEFT"

    table.setStyle(TableStyle([
        ("BACKGROUND", (label_column, 0), (label_column, -1), colors.HexColor("#E8F1EB")),
        ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#222222")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
        ("FONTNAME", (0, 0), (-1, -1), table_font),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ALIGN", (0, 0), (-1, -1), table_alignment),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7)
    ]))

    story.append(table)

    # Risk summary
    high = sum(1 for f in findings if str(f.get("risk", "")).upper() == "HIGH")
    medium = sum(1 for f in findings if str(f.get("risk", "")).upper() == "MEDIUM")
    low = sum(1 for f in findings if str(f.get("risk", "")).upper() == "LOW")

    if language == "ar":
        story.append(Paragraph(
            shape_arabic(t["summary"]),
            styles["ArabicSection"]
        ))
        summary = [
            [shape_arabic(t["high"]), shape_arabic(t["medium"]), shape_arabic(t["low"])],
            [str(high), str(medium), str(low)]
        ]
        summary_font = "NotoSansArabic-Bold"
    else:
        story.append(Paragraph(t["summary"], styles["Section"]))
        summary = [
            [t["high"], t["medium"], t["low"]],
            [str(high), str(medium), str(low)]
        ]
        summary_font = "NotoSans-Bold"

    summary_table = Table(summary, colWidths=[52 * mm] * 3)

    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), colors.HexColor("#FCE4E4")),
        ("BACKGROUND", (1, 0), (1, 0), colors.HexColor("#FFF0D6")),
        ("BACKGROUND", (2, 0), (2, 0), colors.HexColor("#DFF0F8")),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
        ("FONTNAME", (0, 0), (-1, -1), summary_font),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8)
    ]))

    story.append(summary_table)



    # Photographs
    for heading, photo in [
        (t["original"], original_image),
        (t["annotated"], annotated_image)
    ]:
        if language == "ar":
            story.append(Paragraph(
                shape_arabic(heading),
                styles["ArabicSection"]
            ))
        else:
            story.append(Paragraph(heading, styles["Section"]))
        if photo:
            image = photo.copy()
            image.thumbnail((1000, 1000))

            image_buffer = io.BytesIO()
            image.save(image_buffer, format="JPEG", quality=85)
            image_buffer.seek(0)

            pdf_image = PDFImage(
                image_buffer,
                width=160 * mm,
                height=110 * mm,
                kind="proportional"
            )

            story.append(pdf_image)
            story.append(Spacer(1, 8))

    # Findings
    if language == "ar":
        story.append(Paragraph(
            shape_arabic(t["findings"]),
            styles["ArabicSection"]
        ))
    else:
        story.append(Paragraph(t["findings"], styles["Section"]))

    if not findings:
        if language == "ar":
            story.append(Paragraph(
                shape_arabic(t["none"]),
                styles["ArabicBody"]
            ))
        else:
            story.append(Paragraph(t["none"], styles["BodyCustom"]))

    for index, item in enumerate(findings, 1):
        if language == "ar":
            risk_text = shape_arabic(str(item.get("risk", "UNKNOWN")))
            hazard_text = shape_arabic(str(item.get("hazard", "Unspecified hazard")))

            story.append(Paragraph(
                f"<b>{index}. {risk_text} — {hazard_text}</b>",
                styles["ArabicBody"]
            ))
        else:
            story.append(Paragraph(
                f"<b>{index}. {item.get('risk', 'UNKNOWN')} — "
                f"{item.get('hazard', 'Unspecified hazard')}</b>",
                styles["BodyCustom"]
            ))

        if language == "ar":
            evidence_label = shape_arabic(t["evidence"])
            evidence_value = shape_arabic(str(item.get("evidence", "—")))

            story.append(Paragraph(
                f"<b>{evidence_label}:</b> {evidence_value}",
                styles["ArabicBody"]
            ))
        else:
            story.append(Paragraph(
                f"<b>{t['evidence']}:</b> {item.get('evidence', '—')}",
                styles["BodyCustom"]
            ))
        if language == "ar":
            recommendation_label = shape_arabic(t["recommendation"])
            recommendation_value = shape_arabic(
                str(item.get("recommendation", "—"))
            )

            story.append(Paragraph(
                f"<b>{recommendation_label}:</b> {recommendation_value}",
                styles["ArabicBody"]
            ))
        else:
            story.append(Paragraph(
                f"<b>{t['recommendation']}:</b> "
                f"{item.get('recommendation', '—')}",
                styles["BodyCustom"]
            ))

        if language == "ar":
            confidence_label = shape_arabic(t["confidence"])
            confidence_value = shape_arabic(
                str(item.get("confidence", "—"))
            )

            story.append(Paragraph(
                f"<b>{confidence_label}:</b> {confidence_value}",
                styles["ArabicBody"]
            ))
        else:
            story.append(Paragraph(
                f"<b>{t['confidence']}:</b> "
                f"{item.get('confidence', '—')}",
                styles["BodyCustom"]
            ))
    story.append(Spacer(1, 5))

    # Observations and limitations
    if language == "ar":
        story.append(Paragraph(
            shape_arabic(t["observations"]),
            styles["ArabicSection"]
        ))
        story.append(Paragraph(
            shape_arabic(overall_notes or "—"),
            styles["ArabicBody"]
        ))

        story.append(Paragraph(
            shape_arabic(t["limitations"]),
            styles["ArabicSection"]
        ))
        story.append(Paragraph(
            shape_arabic(limitations or "—"),
            styles["ArabicBody"]
        ))
    else:
        story.append(Paragraph(t["observations"], styles["Section"]))
        story.append(Paragraph(overall_notes or "—", styles["BodyCustom"]))

        story.append(Paragraph(t["limitations"], styles["Section"]))
        story.append(Paragraph(limitations or "—", styles["BodyCustom"]))

    if language == "ar":
        story.append(Paragraph(
            f"<b>{shape_arabic(t['disclaimer'])}</b>",
            styles["ArabicBody"]
        ))

        story.append(Spacer(1, 15))

        story.append(Paragraph(
            shape_arabic(t["footer"]),
            styles["ArabicBody"]
        ))
    else:
        story.append(Paragraph(
            f"<b>{t['disclaimer']}</b>",
            styles["BodyCustom"]
        ))

        story.append(Spacer(1, 15))

        story.append(Paragraph(
            t["footer"],
            styles["BodyCustom"]
        ))

    doc.build(story)

    buffer.seek(0)
    return buffer.getvalue()
