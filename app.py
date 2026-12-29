
from pdf_report import create_inspection_pdf
import streamlit as st
from google import genai
from google.genai import types
from PIL import Image, ImageDraw
import json
import io

st.set_page_config(
    page_title="ScoutSafe AI",
    page_icon="🏕️",
    layout="wide"
)

# -----------------------------------------
# LANGUAGE SYSTEM
# -----------------------------------------

LANGUAGES = {
    "English": "en",
    "Română": "ro",
    "العربية": "ar",
    "Français": "fr",
    "Español": "es"
}

TEXT = {
    "en": {
        "subtitle": "Intelligent Field Safety Assistant for Scouting",
        "welcome": "Welcome, Scout Leader!",
        "language": "Choose your language",
        "photo": "📸 Campsite Photograph",
        "upload": "Upload a campsite photograph",
        "details": "📋 Inspection Details",
        "location": "Camp location",
        "activity": "Activity",
        "activities": [
            "General campsite", "Cooking area", "Tent area",
            "Hiking", "Campfire area"
        ],
        "weather": "Weather",
        "weather_options": [
            "Sunny", "Cloudy", "Rainy", "Windy", "Unknown"
        ],
        "participants": "Number of Scouts",
        "inspect": "🔍 Start Inspection",
        "upload_error": "Please upload a photograph first.",
        "analyzing": "🤖 Gemini is analyzing your campsite...",
        "completed": "Inspection analysis completed!",
        "visual": "🛡️ Visual Hazard Detection",
        "image_caption": "AI-estimated hazard locations",
        "image_note": "Colored boxes indicate AI-estimated hazard locations, not verified safety boundaries.",
        "results": "📊 Inspection Results",
        "not_specified": "Not specified",
        "high": "🔴 High Risk",
        "medium": "🟠 Medium Risk",
        "low": "🔵 Low Risk",
        "hazards": "🔎 Identified Hazards",
        "none": "No hazards were identified by the AI. This does not mean the campsite is safe.",
        "evidence": "Visible evidence:",
        "recommendation": "Recommended action:",
        "confidence": "AI confidence:",
        "no_box": "No reliable visual location was provided.",
        "observations": "📝 General Observations",
        "limitations": "Analysis limitations:",
        "warning": "AI-generated findings are preliminary. A qualified human leader must inspect the campsite and verify every finding. This tool does not certify campsite safety.",
        "failed": "AI analysis failed:",
        "footer": "ScoutSafe AI | Version 0.3",
        "unnamed": "Unspecified hazard",
        "risk_names": {
            "HIGH": "HIGH",
            "MEDIUM": "MEDIUM",
            "LOW": "LOW"
        }
    },
    "ro": {
        "subtitle": "Asistent inteligent pentru siguranța activităților de cercetășie",
        "welcome": "Bun venit, lider cercetaș!",
        "language": "Alege limba",
        "photo": "📸 Fotografia taberei",
        "upload": "Încarcă o fotografie a taberei",
        "details": "📋 Detalii despre inspecție",
        "location": "Locația taberei",
        "activity": "Activitatea",
        "activities": [
            "Tabără generală", "Zona de gătit", "Zona corturilor",
            "Drumeție", "Zona focului de tabără"
        ],
        "weather": "Vremea",
        "weather_options": [
            "Însorit", "Noros", "Ploios", "Vântos", "Necunoscut"
        ],
        "participants": "Numărul cercetașilor",
        "inspect": "🔍 Începe inspecția",
        "upload_error": "Te rugăm să încarci mai întâi o fotografie.",
        "analyzing": "🤖 Gemini analizează tabăra...",
        "completed": "Analiza inspecției a fost finalizată!",
        "visual": "🛡️ Detectarea vizuală a pericolelor",
        "image_caption": "Locațiile pericolelor estimate de AI",
        "image_note": "Chenarele colorate indică locații estimate de AI, nu limite de siguranță verificate.",
        "results": "📊 Rezultatele inspecției",
        "not_specified": "Nespecificat",
        "high": "🔴 Risc ridicat",
        "medium": "🟠 Risc mediu",
        "low": "🔵 Risc scăzut",
        "hazards": "🔎 Pericole identificate",
        "none": "AI-ul nu a identificat pericole. Aceasta nu înseamnă că tabăra este sigură.",
        "evidence": "Dovezi vizibile:",
        "recommendation": "Acțiune recomandată:",
        "confidence": "Încrederea AI:",
        "no_box": "Nu a fost furnizată o locație vizuală sigură.",
        "observations": "📝 Observații generale",
        "limitations": "Limitările analizei:",
        "warning": "Rezultatele generate de AI sunt preliminare. Un lider calificat trebuie să inspecteze tabăra și să verifice fiecare constatare. Acest instrument nu certifică siguranța taberei.",
        "failed": "Analiza AI a eșuat:",
        "footer": "ScoutSafe AI | Versiunea 0.3",
        "unnamed": "Pericol nespecificat",
        "risk_names": {
            "HIGH": "RIDICAT",
            "MEDIUM": "MEDIU",
            "LOW": "SCĂZUT"
        }
    },
    "ar": {
        "subtitle": "مساعد ذكي للسلامة الميدانية في الكشافة",
        "welcome": "مرحباً أيها القائد الكشفي!",
        "language": "اختر لغتك",
        "photo": "📸 صورة المخيم",
        "upload": "تحميل صورة للمخيم",
        "details": "📋 تفاصيل الفحص",
        "location": "موقع المخيم",
        "activity": "النشاط",
        "activities": [
            "موقع المخيم العام", "منطقة الطهي", "منطقة الخيام",
            "المشي لمسافات طويلة", "منطقة نار المخيم"
        ],
        "weather": "الطقس",
        "weather_options": [
            "مشمس", "غائم", "ممطر", "عاصف", "غير معروف"
        ],
        "participants": "عدد الكشافة",
        "inspect": "🔍 ابدأ الفحص",
        "upload_error": "يرجى تحميل صورة أولاً.",
        "analyzing": "🤖 يقوم Gemini بتحليل المخيم...",
        "completed": "اكتمل تحليل الفحص!",
        "visual": "🛡️ الكشف البصري عن المخاطر",
        "image_caption": "مواقع المخاطر المقدرة بواسطة الذكاء الاصطناعي",
        "image_note": "تُظهر المربعات الملونة مواقع مخاطر مقدرة وليست حدود سلامة مؤكدة.",
        "results": "📊 نتائج الفحص",
        "not_specified": "غير محدد",
        "high": "🔴 مخاطر عالية",
        "medium": "🟠 مخاطر متوسطة",
        "low": "🔵 مخاطر منخفضة",
        "hazards": "🔎 المخاطر المحددة",
        "none": "لم يحدد الذكاء الاصطناعي أي مخاطر. هذا لا يعني أن المخيم آمن.",
        "evidence": "الأدلة المرئية:",
        "recommendation": "الإجراء الموصى به:",
        "confidence": "ثقة الذكاء الاصطناعي:",
        "no_box": "لم يتم تحديد موقع مرئي موثوق.",
        "observations": "📝 ملاحظات عامة",
        "limitations": "حدود التحليل:",
        "warning": "النتائج التي يولدها الذكاء الاصطناعي أولية. يجب على قائد مؤهل فحص المخيم والتحقق من كل نتيجة. هذه الأداة لا تصادق على سلامة المخيم.",
        "failed": "فشل تحليل الذكاء الاصطناعي:",
        "footer": "ScoutSafe AI | الإصدار 0.3",
        "unnamed": "خطر غير محدد",
        "risk_names": {
            "HIGH": "عالية",
            "MEDIUM": "متوسطة",
            "LOW": "منخفضة"
        }
    },
    "fr": {
        "subtitle": "Assistant intelligent de sécurité sur le terrain pour le scoutisme",
        "welcome": "Bienvenue, chef scout !",
        "language": "Choisissez votre langue",
        "photo": "📸 Photographie du camp",
        "upload": "Télécharger une photo du camp",
        "details": "📋 Détails de l'inspection",
        "location": "Emplacement du camp",
        "activity": "Activité",
        "activities": [
            "Camp général", "Zone de cuisine", "Zone des tentes",
            "Randonnée", "Zone du feu de camp"
        ],
        "weather": "Météo",
        "weather_options": [
            "Ensoleillé", "Nuageux", "Pluvieux", "Venteux", "Inconnu"
        ],
        "participants": "Nombre de scouts",
        "inspect": "🔍 Commencer l'inspection",
        "upload_error": "Veuillez d'abord télécharger une photo.",
        "analyzing": "🤖 Gemini analyse votre camp...",
        "completed": "Analyse de l'inspection terminée !",
        "visual": "🛡️ Détection visuelle des dangers",
        "image_caption": "Emplacements des dangers estimés par l'IA",
        "image_note": "Les cadres colorés indiquent des emplacements estimés par l'IA, pas des limites de sécurité vérifiées.",
        "results": "📊 Résultats de l'inspection",
        "not_specified": "Non précisé",
        "high": "🔴 Risque élevé",
        "medium": "🟠 Risque moyen",
        "low": "🔵 Risque faible",
        "hazards": "🔎 Dangers identifiés",
        "none": "Aucun danger n'a été identifié par l'IA. Cela ne signifie pas que le camp est sûr.",
        "evidence": "Preuves visibles :",
        "recommendation": "Action recommandée :",
        "confidence": "Confiance de l'IA :",
        "no_box": "Aucun emplacement visuel fiable n'a été fourni.",
        "observations": "📝 Observations générales",
        "limitations": "Limites de l'analyse :",
        "warning": "Les résultats générés par l'IA sont préliminaires. Un responsable qualifié doit inspecter le camp et vérifier chaque constatation. Cet outil ne certifie pas la sécurité du camp.",
        "failed": "Échec de l'analyse IA :",
        "footer": "ScoutSafe AI | Version 0.3",
        "unnamed": "Danger non précisé",
        "risk_names": {
            "HIGH": "ÉLEVÉ",
            "MEDIUM": "MOYEN",
            "LOW": "FAIBLE"
        }
    },
    "es": {
        "subtitle": "Asistente inteligente de seguridad de campo para el escultismo",
        "welcome": "¡Bienvenido, jefe scout!",
        "language": "Elige tu idioma",
        "photo": "📸 Fotografía del campamento",
        "upload": "Subir una fotografía del campamento",
        "details": "📋 Detalles de la inspección",
        "location": "Ubicación del campamento",
        "activity": "Actividad",
        "activities": [
            "Campamento general", "Zona de cocina", "Zona de tiendas",
            "Senderismo", "Zona de fogata"
        ],
        "weather": "Clima",
        "weather_options": [
            "Soleado", "Nublado", "Lluvioso", "Ventoso", "Desconocido"
        ],
        "participants": "Número de scouts",
        "inspect": "🔍 Iniciar inspección",
        "upload_error": "Primero debes subir una fotografía.",
        "analyzing": "🤖 Gemini está analizando tu campamento...",
        "completed": "¡Análisis de inspección completado!",
        "visual": "🛡️ Detección visual de peligros",
        "image_caption": "Ubicaciones de peligros estimadas por IA",
        "image_note": "Los cuadros de colores indican ubicaciones estimadas por IA, no límites de seguridad verificados.",
        "results": "📊 Resultados de la inspección",
        "not_specified": "No especificado",
        "high": "🔴 Riesgo alto",
        "medium": "🟠 Riesgo medio",
        "low": "🔵 Riesgo bajo",
        "hazards": "🔎 Peligros identificados",
        "none": "La IA no identificó peligros. Esto no significa que el campamento sea seguro.",
        "evidence": "Evidencia visible:",
        "recommendation": "Acción recomendada:",
        "confidence": "Confianza de la IA:",
        "no_box": "No se proporcionó una ubicación visual fiable.",
        "observations": "📝 Observaciones generales",
        "limitations": "Limitaciones del análisis:",
        "warning": "Los resultados generados por IA son preliminares. Un líder cualificado debe inspeccionar el campamento y verificar cada hallazgo. Esta herramienta no certifica la seguridad del campamento.",
        "failed": "Error en el análisis de IA:",
        "footer": "ScoutSafe AI | Versión 0.3",
        "unnamed": "Peligro no especificado",
        "risk_names": {
            "HIGH": "ALTO",
            "MEDIUM": "MEDIO",
            "LOW": "BAJO"
        }
    }
}

# -----------------------------------------
# LANGUAGE SELECTION
# -----------------------------------------

selected_language = st.selectbox(
    "🌍 Language / Limba / اللغة / Langue / Idioma",
    list(LANGUAGES.keys())
)

lang = LANGUAGES[selected_language]
t = TEXT[lang]

st.title("🏕️ ScoutSafe AI")
st.subheader(t["subtitle"])
st.success(t["welcome"])

st.markdown("---")

# -----------------------------------------
# INSPECTION INPUTS
# -----------------------------------------

col1, col2 = st.columns(2)

with col1:
    st.header(t["photo"])

    photo = st.file_uploader(
        t["upload"],
        type=["jpg", "jpeg", "png"]
    )

    if photo:
        st.image(photo, use_container_width=True)

with col2:
    st.header(t["details"])

    location = st.text_input(t["location"])

    activity = st.selectbox(
        t["activity"],
        t["activities"]
    )

    participants = st.number_input(
        t["participants"],
        min_value=1,
        max_value=500,
        value=12
    )

    weather = st.selectbox(
        t["weather"],
        t["weather_options"]
    )

# -----------------------------------------
# VISUAL ANNOTATION
# -----------------------------------------

def draw_hazards(image, findings, risk_names):

    image = image.copy()
    draw = ImageDraw.Draw(image)

    colors = {
        "HIGH": "red",
        "MEDIUM": "orange",
        "LOW": "deepskyblue"
    }

    width, height = image.size

    for item in findings:
        bbox = item.get("bbox_2d")

        if not isinstance(bbox, list) or len(bbox) != 4:
            continue

        try:
            ymin, xmin, ymax, xmax = [
                max(0, min(1000, int(v))) for v in bbox
            ]

            x1 = int(xmin / 1000 * width)
            y1 = int(ymin / 1000 * height)
            x2 = int(xmax / 1000 * width)
            y2 = int(ymax / 1000 * height)

            if x2 <= x1 or y2 <= y1:
                continue

            risk = str(item.get("risk", "LOW")).upper()
            color = colors.get(risk, "deepskyblue")
            translated_risk = risk_names.get(risk, risk)

            draw.rectangle(
                [x1, y1, x2, y2],
                outline=color,
                width=max(3, width // 300)
            )

            label = f"{translated_risk}: {item.get('hazard', 'Hazard')}"

            draw.text(
                (x1, max(0, y1 - 22)),
                label,
                fill=color,
                stroke_width=2,
                stroke_fill="black"
            )

        except (ValueError, TypeError):
            continue

    return image

# -----------------------------------------
# AI INSPECTION
# -----------------------------------------

if st.button(t["inspect"], use_container_width=True):

    if photo is None:
        st.error(t["upload_error"])

    else:
        try:
            api_key = st.secrets["GEMINI_API_KEY"]
            client = genai.Client(api_key=api_key)

            language_names = {
                "en": "English",
                "ro": "Romanian",
                "ar": "Arabic",
                "fr": "French",
                "es": "Spanish"
            }

            output_language = language_names[lang]

            prompt = f"""
You are ScoutSafe AI, a visual campsite safety
assistant for Scout leaders worldwide.

Analyze the supplied campsite photograph carefully.

The inspection context is:
- Camp location: {location or "Not specified"}
- Activity: {activity}
- Number of participants: {participants}
- Weather: {weather}

Write all human-readable text in {output_language}.

Identify visible potential hazards involving:
1. Physical safety.
2. Fire safety.
3. Environmental risks.
4. Tents and camping equipment.
5. Cooking areas.
6. Potential dangers to children and participants.

Return ONLY valid JSON using this structure:

{{
  "findings": [
    {{
      "hazard": "Description of hazard",
      "risk": "HIGH",
      "evidence": "What is visibly present",
      "recommendation": "Practical safety recommendation",
      "confidence": "HIGH",
      "bbox_2d": [100, 100, 500, 500]
    }}
  ],
  "overall_notes": "General observations",
  "limitations": "What cannot be determined from this image"
}}

IMPORTANT:
- Keep risk values exactly HIGH, MEDIUM or LOW.
- Keep confidence values exactly HIGH, MEDIUM or LOW.
- bbox_2d uses [ymin, xmin, ymax, xmax].
- Coordinates must be integers from 0 to 1000.
- Return null for bbox_2d if a reliable location cannot be identified.
- Never invent objects or hazards.
- Explain the visible evidence for every finding.
- Do not declare any area completely safe.
- If no hazards are identified, return an empty findings list.
- Human verification is always required.
- Distinguish visible evidence from assumptions.
- Do not claim that the photograph proves an area is safe.
"""

            with st.spinner(t["analyzing"]):

                image_part = types.Part.from_bytes(
                    data=photo.getvalue(),
                    mime_type=photo.type
                )

                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=[prompt, image_part],
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json"
                    )
                )

            result = json.loads(response.text)
            findings = result.get("findings", [])

            if not isinstance(findings, list):
                raise ValueError("Invalid findings format.")

            st.success(t["completed"])
            st.divider()

            st.header(t["visual"])

            original_image = Image.open(
                io.BytesIO(photo.getvalue())
            ).convert("RGB")

            annotated_image = draw_hazards(
                original_image,
                findings,
                t["risk_names"]
            )

            st.image(
                annotated_image,
                caption=t["image_caption"],
                use_container_width=True
            )

            st.caption(t["image_note"])
            st.divider()

            st.header(t["results"])

            st.write(t["location"] + ":", location or t["not_specified"])
            st.write(t["activity"] + ":", activity)
            st.write(t["participants"] + ":", participants)
            st.write(t["weather"] + ":", weather)

            high = sum(
                1 for f in findings
                if str(f.get("risk", "")).upper() == "HIGH"
            )

            medium = sum(
                1 for f in findings
                if str(f.get("risk", "")).upper() == "MEDIUM"
            )

            low = sum(
                1 for f in findings
                if str(f.get("risk", "")).upper() == "LOW"
            )

            c1, c2, c3 = st.columns(3)

            c1.metric(t["high"], high)
            c2.metric(t["medium"], medium)
            c3.metric(t["low"], low)

            st.divider()
            st.header(t["hazards"])

            if not findings:
                st.info(t["none"])

            for index, item in enumerate(findings, 1):

                risk = str(item.get("risk", "LOW")).upper()
                translated_risk = t["risk_names"].get(risk, risk)

                with st.expander(
                    f"{index}. {translated_risk} — "
                    f"{item.get('hazard', t['unnamed'])}",
                    expanded=True
                ):
                    st.write("**" + t["evidence"] + "**")
                    st.write(item.get("evidence", t["not_specified"]))

                    st.write("**" + t["recommendation"] + "**")
                    st.write(item.get("recommendation", t["not_specified"]))

                    st.write(
                        "**" + t["confidence"] + "**",
                        item.get("confidence", t["not_specified"])
                    )

                    if item.get("bbox_2d") is None:
                        st.caption(t["no_box"])

            st.divider()
            st.header(t["observations"])

            st.write(
                result.get("overall_notes", t["not_specified"])
            )

            st.write("**" + t["limitations"] + "**")
            st.write(result.get("limitations", t["not_specified"]))

            st.warning(t["warning"])

            # -----------------------------------------
            # PDF INSPECTION REPORT
            # -----------------------------------------

            pdf_bytes = create_inspection_pdf(
                language=lang,
                location=location,
                activity=activity,
                participants=participants,
                weather=weather,
                original_image=original_image,
                annotated_image=annotated_image,
                findings=findings,
                overall_notes=result.get("overall_notes", ""),
                limitations=result.get("limitations", "")
            )

            st.download_button(
                label="📄 Download PDF Inspection Report",
                data=pdf_bytes,
                file_name="ScoutSafe_AI_Inspection_Report.pdf",
                mime="application/pdf",
                use_container_width=True
            )

        except Exception as e:
            st.error(f"{t['failed']} {e}")

st.divider()
st.caption(t["footer"])
