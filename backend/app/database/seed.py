"""Seed clearly labeled educational virtual cases and verified treatment references."""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.constants import CLINICAL_DISCLAIMER
from app.models import TreatmentInformation, VirtualDentalCase

SIMULATED_VIRTUAL_CASES = [
    {
        "code": "SIM-HEALTHY-11",
        "title": "Healthy Maxillary Central Incisor (Simulated)",
        "condition_category": "healthy",
        "tooth_code": "11",
        "affected_surface": "Labial / Incisal",
        "severity_label": "Sound surface (conceptual ICDAS 0)",
        "educational_summary": (
            "Simulated educational example illustrating an intact enamel surface without "
            "visible opacity, breakdown, or discoloration. Routine preventive care and periodic "
            "dental examinations support ongoing oral health."
        ),
        "is_simulated": True,
        "tooth_highlights": {"region": "incisal_labial", "stage": 0, "color_token": "sky"},
        "reference_source": "WHO Oral Health Fact Sheet; CDC Oral Health Prevention",
    },
    {
        "code": "SIM-EARLY-36",
        "title": "Early-Stage Enamel Change on Molar (Simulated)",
        "condition_category": "early_caries",
        "tooth_code": "36",
        "affected_surface": "Occlusal pits and fissures",
        "severity_label": "Early non-cavitated change (conceptual ICDAS 1–2)",
        "educational_summary": (
            "Simulated educational example representing early enamel demineralization appearing "
            "as a subtle white or brownish opacity in occlusal grooves. Early lesions are often "
            "evaluated for non-restorative remineralization and monitoring by a dentist."
        ),
        "is_simulated": True,
        "tooth_highlights": {"region": "occlusal_fissure", "stage": 1, "color_token": "amber"},
        "reference_source": "ADA Caries Management Clinical Practice Guidelines; ICDAS framework",
    },
    {
        "code": "SIM-MOD-46",
        "title": "Suspected Localized Caries on Molar (Simulated)",
        "condition_category": "moderate_caries",
        "tooth_code": "46",
        "affected_surface": "Occlusal / Distal",
        "severity_label": "Localized breakdown or shadow (conceptual ICDAS 3–4)",
        "educational_summary": (
            "Simulated educational example demonstrating localized enamel breakdown or an "
            "underlying dark shadow beneath enamel. Photographs alone cannot determine exact "
            "depth; a dentist uses clinical examination and radiographs where indicated."
        ),
        "is_simulated": True,
        "tooth_highlights": {"region": "occlusal_distal", "stage": 2, "color_token": "orange"},
        "reference_source": "ADA Caries Management Clinical Practice Guidelines; ICDAS framework",
    },
    {
        "code": "SIM-ADV-26",
        "title": "Advanced Cavitated Lesion on Molar (Simulated)",
        "condition_category": "advanced_caries",
        "tooth_code": "26",
        "affected_surface": "Occlusal / Mesial",
        "severity_label": "Distinct / extensive cavity (conceptual ICDAS 5–6)",
        "educational_summary": (
            "Simulated educational example depicting a clearly visible cavitated region where "
            "deeper tooth structure is affected. Prompt evaluation by a qualified dentist is "
            "important to assess pulp status and determine appropriate restorative care."
        ),
        "is_simulated": True,
        "tooth_highlights": {"region": "occlusal_mesial", "stage": 3, "color_token": "rose"},
        "reference_source": "ADA MouthHealthy — Cavities; WHO Oral Health Fact Sheet",
    },
]

EDUCATIONAL_TREATMENT_INFO = [
    {
        "condition_key": "healthy",
        "title": "Healthy Tooth Surface — Preventive Care Education",
        "overview": (
            "Educational information for tooth surfaces showing no obvious visual signs of decay. "
            "A photograph cannot rule out hidden interproximal or sub-surface caries; routine "
            "professional checkups remain essential."
        ),
        "general_care_options": [
            "Maintain consistent twice-daily brushing with fluoridated toothpaste.",
            "Clean between teeth daily to help disrupt biofilm in areas a toothbrush cannot reach.",
            "Follow a balanced diet mindful of frequent free-sugar exposure.",
        ],
        "professional_pathway": [
            "Periodic routine dental examination for visual-tactile assessment.",
            "Individualized caries-risk discussion with a licensed dental professional.",
            "Professional preventive sealants on molar fissures where clinically indicated.",
        ],
        "prevention_tips": [
            "Limit frequent snacking on foods and drinks high in free sugars.",
            "Drink fluoridated water where available.",
            "Schedule regular checkups as advised by your dentist.",
        ],
        "source_name": "CDC Oral Health — Prevention",
        "source_url": "https://www.cdc.gov/oral-health/prevention/index.html",
        "safety_disclaimer": CLINICAL_DISCLAIMER,
    },
    {
        "condition_key": "early_caries",
        "title": "Possible Early-Stage Decay — Educational Information",
        "overview": (
            "Educational overview of suspected early enamel changes (possible finding requiring "
            "professional review). Early non-cavitated lesions may be monitored or managed with "
            "non-restorative preventive strategies under a dentist's guidance."
        ),
        "general_care_options": [
            "Discuss plaque-control techniques focusing on the affected area.",
            "Ask a dental professional about fluoride-based remineralization approaches.",
            "Reduce frequency of fermentable carbohydrate and free-sugar intake.",
        ],
        "professional_pathway": [
            "In-person clinical examination including drying and careful visual inspection.",
            "Caries risk assessment and consideration of non-restorative options (such as sealants or topical fluoride).",
            "Follow-up monitoring to observe whether the surface stabilizes or progresses.",
        ],
        "prevention_tips": [
            "Avoid sipping sugary beverages over extended periods.",
            "Use gentle, thorough brushing along grooves and gumlines.",
            "Bring noted regions to your dentist for confirmation rather than self-diagnosing.",
        ],
        "source_name": "ADA — Caries Management Clinical Practice Guidelines",
        "source_url": (
            "https://www.ada.org/resources/research/science-and-research-institute/"
            "evidence-based-dental-research/caries-management-clinical-practice-guidelines"
        ),
        "safety_disclaimer": CLINICAL_DISCLAIMER,
    },
    {
        "condition_key": "moderate_caries",
        "title": "Suspected Localized Dental Caries — Educational Information",
        "overview": (
            "General educational information for an AI-detected or simulated region suggesting "
            "localized enamel breakdown or shadow. Only a qualified dentist can confirm depth "
            "and extent using clinical exam and diagnostic imaging when appropriate."
        ),
        "general_care_options": [
            "Keep the area gently clean to minimize trapped food debris until reviewed.",
            "Avoid biting hard objects directly on the suspected region.",
            "Track any sensitivity to hot, cold, or sweet foods to share with your dentist.",
        ],
        "professional_pathway": [
            "Comprehensive dental assessment including tactile/visual evaluation.",
            "Diagnostic radiographs if determined necessary by the dentist to evaluate depth.",
            "Discussion of conservative restorative or lesion-arrest options tailored to the individual tooth.",
        ],
        "prevention_tips": [
            "Continue daily oral hygiene on all surfaces.",
            "Minimize sticky, sugary snacks between meals.",
            "Do not delay scheduling a professional evaluation if discomfort develops.",
        ],
        "source_name": "ADA — Caries Risk Assessment and Management",
        "source_url": (
            "https://www.ada.org/resources/ada-library/oral-health-topics/"
            "caries-risk-assessment-and-management"
        ),
        "safety_disclaimer": CLINICAL_DISCLAIMER,
    },
    {
        "condition_key": "advanced_caries",
        "title": "Possible Advanced Caries — Educational Information",
        "overview": (
            "Educational information for suspected extensive cavitation (possible finding; "
            "professional dental assessment required). Deeper decay requires timely evaluation "
            "by a qualified dentist to protect tooth vitality and surrounding tissues."
        ),
        "general_care_options": [
            "Arrange an appointment with a licensed dentist promptly for direct assessment.",
            "Share any symptoms (pain, lingering temperature sensitivity, swelling) during evaluation.",
            "Avoid home remedies claiming to cure or fill cavities.",
        ],
        "professional_pathway": [
            "Urgent or prompt clinical examination and appropriate diagnostic imaging.",
            "Assessment of remaining tooth structure and pulp vitality by a dentist.",
            "Evidence-based discussion of restorative or endodontic care options determined clinically.",
        ],
        "prevention_tips": [
            "Early evaluation typically preserves more healthy tooth structure.",
            "WHO highlights reducing free sugars and ensuring fluoride exposure to prevent future lesions.",
            "Seek prompt care if facial swelling, fever, or severe pain occurs.",
        ],
        "source_name": "WHO — Oral Health Fact Sheet",
        "source_url": "https://www.who.int/news-room/fact-sheets/detail/oral-health",
        "safety_disclaimer": CLINICAL_DISCLAIMER,
    },
]


def seed_educational_data(db: Session) -> None:
    """Idempotently populate simulated virtual cases and sourced educational content."""
    for item in SIMULATED_VIRTUAL_CASES:
        existing = db.query(VirtualDentalCase).filter_by(code=item["code"]).first()
        if existing is None:
            db.add(VirtualDentalCase(**item))

    for item in EDUCATIONAL_TREATMENT_INFO:
        existing = db.query(TreatmentInformation).filter_by(condition_key=item["condition_key"]).first()
        if existing is None:
            db.add(TreatmentInformation(**item))

    db.commit()
