"""PDF report generation service using ReportLab.

Produces clean academic assessment reports without exposing arbitrary filesystem
paths and without fabricating AI predictions when no trained model exists.
"""
from __future__ import annotations

import io
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional
from xml.sax.saxutils import escape

from fastapi import HTTPException, status
from PIL import Image
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    HRFlowable,
    Image as RLImage,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from sqlalchemy.orm import Session, selectinload

from app.core.config import Settings
from app.core.constants import (
    CLINICAL_DISCLAIMER,
    MODEL_UNAVAILABLE_MESSAGE,
    NO_DETECTIONS_MESSAGE,
    PHASE7_MODEL_METADATA,
)
from app.core.security import resolve_within_directory
from app.models import (
    Assessment,
    Case,
    GeneratedReport,
    TreatmentInformation,
    UploadedImage,
)
from app.services.image_service import get_image_file_path


def _safe_text(value: Optional[str]) -> str:
    return escape((value or "").strip())


def _build_rl_image(image_path: Path, max_width: float = 12.0 * cm, max_height: float = 5.4 * cm) -> Optional[RLImage]:
    """Convert stored image to a bounded ReportLab flowable safely in memory."""
    try:
        with Image.open(image_path) as img:
            rgb = img.convert("RGB")
            w_px, h_px = rgb.size
            if w_px <= 0 or h_px <= 0:
                return None
            scale = min(max_width / w_px, max_height / h_px, 1.0)
            draw_w = w_px * scale
            draw_h = h_px * scale
            buf = io.BytesIO()
            rgb.save(buf, format="JPEG", quality=88)
            buf.seek(0)
            return RLImage(buf, width=draw_w, height=draw_h)
    except Exception:
        return None


def generate_case_pdf_report(
    db: Session,
    settings: Settings,
    case_id: int,
    assessment_id: Optional[int] = None,
    include_original_image: bool = True,
    condition_key: Optional[str] = None,
) -> GeneratedReport:
    """Create a PDF report in REPORTS_DIR and persist its metadata in the DB."""
    case = (
        db.query(Case)
        .options(
            selectinload(Case.virtual_case),
            selectinload(Case.images),
            selectinload(Case.assessments).selectinload(Assessment.model_version),
            selectinload(Case.notes),
        )
        .filter(Case.id == case_id)
        .first()
    )
    if case is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Case id={case_id} was not found.",
        )

    assessment: Optional[Assessment] = None
    if assessment_id is not None:
        assessment = (
            db.query(Assessment)
            .options(selectinload(Assessment.model_version), selectinload(Assessment.image))
            .filter(Assessment.id == assessment_id, Assessment.case_id == case_id)
            .first()
        )
        if assessment is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Assessment id={assessment_id} was not found for case id={case_id}.",
            )
    elif case.assessments:
        assessment = sorted(case.assessments, key=lambda a: a.created_at, reverse=True)[0]

    selected_image: Optional[UploadedImage] = None
    if assessment is not None:
        selected_image = next((img for img in case.images if img.id == assessment.image_id), None)
    if selected_image is None and case.images:
        selected_image = sorted(case.images, key=lambda i: i.uploaded_at, reverse=True)[0]

    # Select educational treatment info safely if requested or linked via virtual case.
    edu_key = condition_key
    if not edu_key and case.virtual_case is not None:
        edu_key = case.virtual_case.condition_category
    treatment_info: Optional[TreatmentInformation] = None
    if edu_key:
        treatment_info = (
            db.query(TreatmentInformation)
            .filter(TreatmentInformation.condition_key == edu_key)
            .first()
        )
    if treatment_info is None:
        treatment_info = (
            db.query(TreatmentInformation)
            .filter(TreatmentInformation.condition_key == "early_caries")
            .first()
        )

    has_real_ai = bool(
        assessment is not None
        and assessment.status == "completed"
        and assessment.model_version is not None
        and assessment.predictions is not None
    )

    now_utc = datetime.now(timezone.utc)
    report_filename = f"report_{case.case_reference}_{uuid.uuid4().hex[:8]}.pdf"
    reports_root = settings.reports_dir_path
    reports_root.mkdir(parents=True, exist_ok=True)
    target_path = resolve_within_directory(reports_root, report_filename)

    pdf_buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        pdf_buffer,
        pagesize=A4,
        leftMargin=1.8 * cm,
        rightMargin=1.8 * cm,
        topMargin=1.4 * cm,
        bottomMargin=1.4 * cm,
        title=f"Dental Assessment Report - {case.case_reference}",
        author="AI-Assisted Dental Image Assessment System",
    )

    styles = getSampleStyleSheet()
    navy = colors.HexColor("#0F172A")
    sky = colors.HexColor("#0284C7")
    soft_bg = colors.HexColor("#F0F7FF")
    amber_bg = colors.HexColor("#FFFBEB")
    amber_border = colors.HexColor("#D97706")
    slate = colors.HexColor("#475569")
    border_col = colors.HexColor("#CBD5E1")

    title_style = ParagraphStyle(
        "ReportTitle", parent=styles["Heading1"], fontSize=16, textColor=navy, spaceAfter=4
    )
    subtitle_style = ParagraphStyle(
        "ReportSubtitle", parent=styles["Normal"], fontSize=9.5, textColor=sky, spaceAfter=10
    )
    h2_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=11.5,
        textColor=navy,
        spaceBefore=12,
        spaceAfter=5,
        keepWithNext=True,
    )
    body_style = ParagraphStyle(
        "Body", parent=styles["Normal"], fontSize=9.5, leading=13.5, textColor=colors.HexColor("#1E293B")
    )
    small_style = ParagraphStyle(
        "Small", parent=styles["Normal"], fontSize=8.5, leading=12, textColor=slate
    )
    disclaimer_style = ParagraphStyle(
        "Disclaimer", parent=styles["Normal"], fontSize=8.5, leading=12, textColor=colors.HexColor("#78350F")
    )

    story: List[object] = []

    # Header
    story.append(Paragraph("AI-Assisted Dental Image Assessment and Virtual Treatment Planning System", title_style))
    story.append(Paragraph("Academic &amp; Educational Assessment Report — Non-Diagnostic", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=sky, spaceAfter=10))

    # Case summary table
    meta_rows = [
        ["Case Reference ID", _safe_text(case.case_reference), "Report Date (UTC)", now_utc.strftime("%Y-%m-%d %H:%M UTC")],
        ["Case Title", _safe_text(case.title), "Case Status", _safe_text(case.status.upper())],
        [
            "AI Assessment Status",
            "Completed (Real Model)" if has_real_ai else "Model Not Yet Available",
            "Model Version",
            _safe_text(assessment.model_version.version) if (has_real_ai and assessment and assessment.model_version) else "None (untrained)",
        ],
    ]
    meta_table = Table(meta_rows, colWidths=[3.4 * cm, 5.4 * cm, 3.4 * cm, 4.8 * cm])
    meta_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), soft_bg),
                ("BACKGROUND", (2, 0), (2, -1), soft_bg),
                ("TEXTCOLOR", (0, 0), (-1, -1), navy),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                ("GRID", (0, 0), (-1, -1), 0.5, border_col),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.append(meta_table)

    if case.description:
        story.append(Spacer(1, 6))
        story.append(Paragraph(f"<b>Case Description:</b> {_safe_text(case.description)}", body_style))

    # Original image
    if include_original_image and selected_image is not None:
        story.append(Paragraph("Uploaded Intraoral Photograph", h2_style))
        try:
            img_path = get_image_file_path(selected_image, settings)
            rl_img = _build_rl_image(img_path)
        except HTTPException:
            rl_img = None
        if rl_img is not None:
            story.append(rl_img)
            story.append(
                Paragraph(
                    f"Original display filename: {_safe_text(selected_image.original_filename)} | "
                    f"Dimensions: {selected_image.width_px}x{selected_image.height_px} px | "
                    f"SHA-256: {selected_image.sha256_checksum[:16]}...",
                    small_style,
                )
            )
        else:
            story.append(Paragraph("Stored image could not be embedded in this report.", small_style))

    # AI Assessment Section
    story.append(Paragraph("AI Assessment Details", h2_style))
    if has_real_ai and assessment is not None and assessment.model_version is not None:
        pred_payload = assessment.predictions if isinstance(assessment.predictions, dict) else {}
        device_label = _safe_text(str(pred_payload.get("device", "cpu")))
        inf_ms = pred_payload.get("inference_time_ms")
        inf_str = f"{float(inf_ms):.1f} ms" if inf_ms is not None else "N/A"
        detections = pred_payload.get("detections") or []
        count_upper_d = int(pred_payload.get("count_D", sum(1 for d in detections if d.get("class_name") == "D")))
        count_lower_d = int(pred_payload.get("count_d", sum(1 for d in detections if d.get("class_name") == "d")))
        ts_str = assessment.created_at.strftime("%Y-%m-%d %H:%M UTC") if assessment.created_at else "N/A"

        story.append(
            Paragraph(
                f"<b>Status:</b> Completed | <b>Model:</b> {_safe_text(assessment.model_version.name)} "
                f"({_safe_text(assessment.model_version.version)}) | <b>Device:</b> {device_label} | "
                f"<b>Confidence Threshold:</b> {assessment.confidence_threshold:.2f} | "
                f"<b>Inference Time:</b> {inf_str} | <b>Assessed:</b> {ts_str}",
                body_style,
            )
        )
        story.append(
            Paragraph(
                f"<b>Predicted Region Counts:</b> Total: {len(detections)} &nbsp;|&nbsp; "
                f"D (Permanent-tooth category): {count_upper_d} &nbsp;|&nbsp; "
                f"d (Primary-tooth category): {count_lower_d}",
                body_style,
            )
        )

        # Embed annotated prediction visualization if stored safely
        if assessment.annotated_image_path:
            try:
                vis_path = resolve_within_directory(settings.predictions_dir_path, assessment.annotated_image_path)
                vis_img = _build_rl_image(vis_path) if vis_path.is_file() else None
            except ValueError:
                vis_img = None
            if vis_img is not None:
                story.append(Spacer(1, 4))
                story.append(Paragraph("<b>Annotated AI Prediction Visualization</b>", body_style))
                story.append(vis_img)
                story.append(
                    Paragraph(
                        "Legend: D = Permanent-tooth category (sky blue) | d = Primary-tooth category (amber). "
                        "Bounding boxes mark possible affected-tooth regions, not exact cavity boundaries.",
                        small_style,
                    )
                )

        if detections:
            det_rows = [["Class", "Category Meaning", "Model Confidence", "Box (xyxy)"]]
            for det in detections[:25]:
                lbl = str(det.get("class_name") or det.get("label") or "")
                meaning = (
                    "Permanent tooth (possible affected region)"
                    if lbl == "D"
                    else "Primary tooth (possible affected region)"
                    if lbl == "d"
                    else "AI-predicted region for professional review"
                )
                conf = det.get("confidence")
                conf_str = f"{float(conf) * 100:.1f}%" if conf is not None else "N/A"
                bbox = det.get("bbox_xyxy") or det.get("bbox") or []
                det_rows.append([_safe_text(lbl), meaning, conf_str, _safe_text(str(bbox))])
            det_table = Table(det_rows, colWidths=[1.6 * cm, 7.6 * cm, 2.6 * cm, 5.2 * cm])
            det_table.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), soft_bg),
                        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                        ("FONTSIZE", (0, 0), (-1, -1), 8),
                        ("GRID", (0, 0), (-1, -1), 0.5, border_col),
                    ]
                )
            )
            story.append(Spacer(1, 4))
            story.append(det_table)
        else:
            story.append(Spacer(1, 4))
            story.append(Paragraph(f"<i>{_safe_text(NO_DETECTIONS_MESSAGE)}</i>", small_style))

        m_all = PHASE7_MODEL_METADATA["test_metrics"]["overall"]
        story.append(Spacer(1, 3))
        story.append(
            Paragraph(
                f"<i>Reference Phase 7 test evaluation (YOLOv8s, 69 epochs, best epoch 49, imgsz 640): "
                f"Precision {m_all['precision']:.4f}, Recall {m_all['recall']:.4f}, "
                f"mAP@0.5 {m_all['mAP50']:.4f}, mAP@0.5:0.95 {m_all['mAP50_95']:.4f}. "
                "Confidence values are model scores, not calibrated probabilities of disease.</i>",
                small_style,
            )
        )
    else:
        unavailable_text = _safe_text(assessment.summary) if assessment is not None else _safe_text(MODEL_UNAVAILABLE_MESSAGE)
        unavail_box = Table(
            [[Paragraph(f"<b>AI Output Unavailable — No Fabricated Predictions</b><br/>{unavailable_text}", disclaimer_style)]],
            colWidths=[17.0 * cm],
        )
        unavail_box.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), amber_bg),
                    ("BOX", (0, 0), (-1, -1), 0.75, amber_border),
                    ("LEFTPADDING", (0, 0), (-1, -1), 8),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                    ("TOPPADDING", (0, 0), (-1, -1), 7),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ]
            )
        )
        story.append(unavail_box)

    # Virtual Dental Case (if linked)
    if case.virtual_case is not None:
        vc = case.virtual_case
        story.append(Paragraph("Linked Virtual Dental Simulation Case (Simulated Educational Example)", h2_style))
        story.append(
            Paragraph(
                f"<b>{_safe_text(vc.title)}</b> (Code: {_safe_text(vc.code)}, Tooth: {_safe_text(vc.tooth_code)}, "
                f"Surface: {_safe_text(vc.affected_surface)})<br/>{_safe_text(vc.educational_summary)}<br/>"
                f"<i>Reference: {_safe_text(vc.reference_source)}</i>",
                body_style,
            )
        )

    # Educational Treatment Planning Section
    if treatment_info is not None:
        story.append(Paragraph("Educational Treatment-Planning Information (Non-Prescriptive)", h2_style))
        story.append(Paragraph(f"<b>{_safe_text(treatment_info.title)}</b>", body_style))
        story.append(Paragraph(_safe_text(treatment_info.overview), body_style))
        story.append(Spacer(1, 3))
        story.append(Paragraph("<b>General Care Considerations:</b>", body_style))
        for item in treatment_info.general_care_options:
            story.append(Paragraph(f"&bull; {_safe_text(item)}", small_style))
        story.append(Spacer(1, 3))
        story.append(Paragraph("<b>Possible Pathway for Professional Dental Evaluation:</b>", body_style))
        for item in treatment_info.professional_pathway:
            story.append(Paragraph(f"&bull; {_safe_text(item)}", small_style))
        story.append(Spacer(1, 2))
        story.append(
            Paragraph(
                f"<i>Source: {_safe_text(treatment_info.source_name)} ({_safe_text(treatment_info.source_url)})</i>",
                small_style,
            )
        )

    # Case Notes
    story.append(Paragraph("Reviewer Notes", h2_style))
    if case.notes:
        for note in sorted(case.notes, key=lambda n: n.created_at):
            ts = note.created_at.strftime("%Y-%m-%d %H:%M UTC") if note.created_at else ""
            story.append(
                Paragraph(
                    f"<b>{_safe_text(note.author_label)}</b> ({ts}): {_safe_text(note.note_text)}",
                    small_style,
                )
            )
            story.append(Spacer(1, 2))
    else:
        story.append(Paragraph("No notes recorded for this case.", small_style))

    # Dataset & Disclaimer Footer
    story.append(Paragraph("Dataset Reference &amp; Important Clinical Disclaimer", h2_style))
    story.append(
        Paragraph(
            "Candidate research dataset: Annotated Intraoral Image Dataset for Dental Caries Detection "
            "(Ahmed et al., Scientific Data 2025, DOI: 10.1038/s41597-025-05647-9; Zenodo DOI: "
            "10.5281/zenodo.14827784, License: CC BY 4.0). Object-detection labels: d = primary tooth "
            "with visible decay; D = permanent tooth with visible decay.",
            small_style,
        )
    )
    story.append(Spacer(1, 6))
    disclaimer_box = Table(
        [[Paragraph(f"<b>IMPORTANT DISCLAIMER:</b> {_safe_text(CLINICAL_DISCLAIMER)}", disclaimer_style)]],
        colWidths=[17.0 * cm],
    )
    disclaimer_box.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), soft_bg),
                ("BOX", (0, 0), (-1, -1), 0.75, sky),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(disclaimer_box)

    doc.build(story)
    pdf_bytes = pdf_buffer.getvalue()
    target_path.write_bytes(pdf_bytes)

    report = GeneratedReport(
        case_id=case.id,
        assessment_id=assessment.id if assessment is not None else None,
        report_filename=report_filename,
        relative_storage_path=report_filename,
        file_size_bytes=len(pdf_bytes),
        includes_ai_predictions=has_real_ai,
    )
    try:
        db.add(report)
        db.commit()
        db.refresh(report)
    except Exception:
        db.rollback()
        if target_path.exists():
            target_path.unlink()
        raise

    return report


def get_report_file_path(report: GeneratedReport, settings: Settings) -> Path:
    """Resolve stored PDF report path strictly inside REPORTS_DIR."""
    try:
        resolved = resolve_within_directory(settings.reports_dir_path, report.relative_storage_path)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid stored report reference.",
        ) from exc
    if not resolved.is_file():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Stored PDF report file could not be found on disk.",
        )
    return resolved
