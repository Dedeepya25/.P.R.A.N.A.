"""Documents and OCR router stubs (Day-2 scaffolding; owned by Member A)."""

from typing import Annotated, Literal

from fastapi import APIRouter, Depends, File, Form, Query, Response, UploadFile, status

from app.deps import get_current_user
from app.models.user import User
from app.schemas.common import ReminderTimeOut
from app.schemas.documents import (
    ConfirmedRecordSummary,
    DocumentConfirmRequest,
    DocumentConfirmResponse,
    DocumentDetailResponse,
    DocumentListItem,
    DocumentPrecheckResponse,
    DocumentRetryRequest,
    DocumentUploadResponse,
    NormalizedBox,
    OcrFieldValue,
    OcrHeader,
    OcrLabItem,
    OcrPrescriptionFields,
    OcrPrescriptionItem,
    PrecheckIssue,
    ReminderDefaultItem,
)

router = APIRouter(tags=["documents"])

_STUB_PNG_BYTES = (
    b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
    b"\x08\x06\x00\x00\x00\x1f\x15c4\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00"
    b"\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
)


def _example_document_detail(
    doc_id: str,
    ocr_method: str = "tesseract",
    *,
    flagged_drug: bool = True,
) -> DocumentDetailResponse:
    return DocumentDetailResponse(
        id=doc_id,
        status="needs_review",
        doc_type="prescription",
        page_count=1,
        ocr_method=ocr_method,
        is_handwritten=False,
        header=OcrHeader(
            record_date=OcrFieldValue(
                value="2026-10-14",
                confidence=0.93,
                flagged=False,
                box=NormalizedBox(page=1, x=0.62, y=0.08, w=0.2, h=0.03),
            ),
            doctor_name=OcrFieldValue(
                value="Dr. S. Rao",
                confidence=0.9,
                flagged=False,
                box=NormalizedBox(),
            ),
            clinic_name=OcrFieldValue(
                value="City Clinic",
                confidence=0.82,
                flagged=False,
                box=NormalizedBox(),
            ),
        ),
        items=[
            OcrPrescriptionItem(
                item_id="tmp-1",
                kind="prescription_item",
                fields=OcrPrescriptionFields(
                    drug_name=OcrFieldValue(
                        value="Metformin",
                        raw="Metformln",
                        confidence=0.71,
                        flagged=flagged_drug,
                        suggestion="Metformin",
                        box=NormalizedBox(),
                    ),
                    strength=OcrFieldValue(
                        value="500 mg",
                        confidence=0.95,
                        flagged=False,
                        box=NormalizedBox(),
                    ),
                    frequency=OcrFieldValue(
                        value="1-0-1",
                        text="Morning and night",
                        confidence=0.9,
                        flagged=False,
                        box=NormalizedBox(),
                    ),
                    duration=OcrFieldValue(
                        value="30 days",
                        confidence=0.88,
                        flagged=False,
                        box=NormalizedBox(),
                    ),
                    timing=OcrFieldValue(
                        value="After food",
                        confidence=0.8,
                        flagged=False,
                        box=NormalizedBox(),
                    ),
                ),
            )
        ],
        lab_items=[
            OcrLabItem(
                item_id="tmp-2",
                test_name=OcrFieldValue(
                    value="HbA1c", confidence=0.97, flagged=False, box=NormalizedBox()
                ),
                value=OcrFieldValue(
                    value="7.4", confidence=0.99, flagged=False, box=NormalizedBox()
                ),
                unit=OcrFieldValue(
                    value="%", confidence=0.9, flagged=False, box=NormalizedBox()
                ),
                ref_range=OcrFieldValue(
                    value="4.0-5.6", confidence=0.85, flagged=False, box=NormalizedBox()
                ),
                flag="high",
            )
        ],
        warnings=["Page looked rotated; auto-corrected."],
    )


@router.post("/documents/precheck", response_model=DocumentPrecheckResponse)
def precheck_document(
    current_user: Annotated[User, Depends(get_current_user)],
    file: Annotated[UploadFile, File()],
) -> DocumentPrecheckResponse:
    """Run image quality precheck without storing the file (stub)."""
    return DocumentPrecheckResponse(
        ok=True,
        issues=[PrecheckIssue(code="skewed", message="Slightly tilted; still readable.")],
        tips=["Hold phone flat above the page."],
    )


@router.post(
    "/documents",
    response_model=DocumentUploadResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def upload_document(
    current_user: Annotated[User, Depends(get_current_user)],
    file: Annotated[UploadFile, File()],
    doc_type: Annotated[Literal["auto", "prescription", "lab_report"], Form()] = "auto",
    handwritten: Annotated[bool, Form()] = False,
    handwriting_consent: Annotated[bool, Form()] = False,
) -> DocumentUploadResponse:
    """Upload a document for OCR processing (stub)."""
    return DocumentUploadResponse(
        id="doc-stub-1",
        status="processing",
        ocr_method="cloud_vision" if handwritten else "tesseract",
    )


@router.get("/documents", response_model=list[DocumentListItem])
def list_documents(
    current_user: Annotated[User, Depends(get_current_user)],
    doc_status: str | None = Query(default=None, alias="status"),
    doc_type: str | None = Query(default=None),
    q: str | None = Query(default=None),
) -> list[DocumentListItem]:
    """List owner's uploaded documents (stub)."""
    return [
        DocumentListItem(
            id="doc-stub-1",
            filename="prescription.png",
            doc_type="prescription",
            status="needs_review",
            uploaded_at="2026-10-14T09:00:00Z",
            flagged_count=1,
            original_retained=True,
        )
    ]


@router.get("/documents/{document_id}", response_model=DocumentDetailResponse)
def get_document_detail(
    document_id: str,
    current_user: Annotated[User, Depends(get_current_user)],
) -> DocumentDetailResponse:
    """Return OCR result for a document (stub)."""
    return _example_document_detail(document_id)


@router.get(
    "/documents/{document_id}/file",
    responses={200: {"content": {"image/png": {}}}},
)
def get_document_file(
    document_id: str,
    current_user: Annotated[User, Depends(get_current_user)],
    page: int = Query(default=1, ge=1),
) -> Response:
    """Stream decrypted original document page as PNG (stub)."""
    return Response(
        content=_STUB_PNG_BYTES,
        media_type="image/png",
        headers={"Cache-Control": "no-store"},
    )


@router.put("/documents/{document_id}/confirm", response_model=DocumentConfirmResponse)
def confirm_document(
    document_id: str,
    payload: DocumentConfirmRequest,
    current_user: Annotated[User, Depends(get_current_user)],
) -> DocumentConfirmResponse:
    """Confirm reviewed OCR results (stub)."""
    return DocumentConfirmResponse(
        records=[
            ConfirmedRecordSummary(
                id="record-stub-1",
                record_type="prescription_item",
                record_date="2026-10-14",
            )
        ],
        reminder_defaults=[
            ReminderDefaultItem(
                record_id="record-stub-1",
                drug_name="Metformin",
                dose_text="500 mg",
                start_date="2026-10-14",
                end_date="2026-11-13",
                as_needed=False,
                times=[
                    ReminderTimeOut(
                        id="time-stub-1",
                        anchor="breakfast",
                        relation="after",
                        offset_minutes=15,
                        custom_time=None,
                        days_of_week=None,
                        enabled=True,
                        resolved_time="08:15",
                    )
                ],
            )
        ],
        suggestions_created=1,
    )


@router.post(
    "/documents/{document_id}/retry",
    response_model=DocumentUploadResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def retry_document_ocr(
    document_id: str,
    current_user: Annotated[User, Depends(get_current_user)],
    payload: DocumentRetryRequest | None = None,
) -> DocumentUploadResponse:
    """Re-run OCR on a document (stub)."""
    is_hw = payload.handwritten if payload else False
    return DocumentUploadResponse(
        id=document_id,
        status="processing",
        ocr_method="cloud_vision" if is_hw else "tesseract",
    )


@router.post("/documents/{document_id}/manual", response_model=DocumentDetailResponse)
def switch_document_manual(
    document_id: str,
    current_user: Annotated[User, Depends(get_current_user)],
) -> DocumentDetailResponse:
    """Switch document to assisted manual entry (stub)."""
    return _example_document_detail(document_id, ocr_method="manual", flagged_drug=False)


@router.delete("/documents/{document_id}/original", status_code=status.HTTP_204_NO_CONTENT)
def delete_document_original(
    document_id: str,
    current_user: Annotated[User, Depends(get_current_user)],
) -> Response:
    """Delete encrypted original file while keeping confirmed records (stub)."""
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.delete("/documents/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    document_id: str,
    current_user: Annotated[User, Depends(get_current_user)],
) -> Response:
    """Delete document, records, lab values, and linked reminders (stub)."""
    return Response(status_code=status.HTTP_204_NO_CONTENT)
