"""Emergency (owner) router stubs matching spec 04_API.md."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response, status

from app.deps import get_current_user
from app.models.user import User
from app.schemas.common import (
    EmergencyConditionItem,
    EmergencyGuidanceItem,
    EmergencyHeadline,
    EmergencyMedicationItem,
    EmergencyNumbers,
    PublicEmergencyContact,
    PublicEmergencyResponse,
)
from app.schemas.emergency import (
    EmergencyContactIn,
    EmergencyContactOut,
    EmergencyProfilePayload,
    EmergencySuggestionItem,
    QrRotateResponse,
    QrStatusResponse,
    SuggestionActionResponse,
    TestAlertResponse,
)

router = APIRouter(tags=["emergency"])


def _example_public_emergency() -> PublicEmergencyResponse:
    return PublicEmergencyResponse(
        first_name="Neha",
        surname_initial="K",
        age=26,
        blood_group="A+",
        blood_group_note="Patient-reported. Not for transfusion decisions.",
        headline=EmergencyHeadline(
            key="epilepsy",
            title="EPILEPSY",
            text="May have a seizure without warning. Tell emergency services.",
        ),
        allergies=[],
        conditions=[EmergencyConditionItem(label="Epilepsy", guidance_key="epilepsy")],
        medications=[EmergencyMedicationItem(name="Levetiracetam", dose="500 mg")],
        guidance=[
            EmergencyGuidanceItem(
                key="epilepsy",
                display_name="Epilepsy",
                look_for="Sudden collapse or rhythmic jerking.",
                do=["Cushion head", "Turn onto side after jerking stops"],
                dont=["Put anything in mouth", "Restrain movements"],
                call_108_if=["Seizure lasts over 5 minutes"],
                reviewed=True,
            )
        ],
        contacts=[PublicEmergencyContact(name="Suresh", relation="Father", phone="+919000000001")],
        notes="",
        emergency_numbers=EmergencyNumbers(general="112", ambulance="108"),
        updated_at="2026-11-12T10:00:00Z",
        entered_by="patient",
    )


@router.get("/emergency/profile", response_model=EmergencyProfilePayload)
def get_emergency_profile(
    current_user: Annotated[User, Depends(get_current_user)],
) -> EmergencyProfilePayload:
    """Return owner's emergency profile (stub)."""
    return EmergencyProfilePayload(
        blood_group="A+",
        allergies=[],
        conditions=[EmergencyConditionItem(label="Epilepsy", guidance_key="epilepsy")],
        headline_condition_key="epilepsy",
        critical_medications=[EmergencyMedicationItem(name="Levetiracetam", dose="500 mg")],
        notes="",
        notify_on_scan=True,
        profile_updated_at="2026-11-12T10:00:00Z",
    )


@router.put("/emergency/profile", response_model=EmergencyProfilePayload)
def put_emergency_profile(
    payload: EmergencyProfilePayload,
    current_user: Annotated[User, Depends(get_current_user)],
) -> EmergencyProfilePayload:
    """Upsert owner's emergency profile (stub)."""
    return payload.model_copy(update={"profile_updated_at": "2026-11-12T10:00:00Z"})


@router.get("/emergency/preview", response_model=PublicEmergencyResponse)
def get_emergency_preview(
    current_user: Annotated[User, Depends(get_current_user)],
) -> PublicEmergencyResponse:
    """Preview exact public emergency payload (stub)."""
    return _example_public_emergency()


@router.get("/emergency/contacts", response_model=list[EmergencyContactOut])
def list_emergency_contacts(
    current_user: Annotated[User, Depends(get_current_user)],
) -> list[EmergencyContactOut]:
    """List owner's emergency contacts (stub)."""
    return [
        EmergencyContactOut(
            id="contact-stub-1",
            name="Suresh",
            relation="Father",
            email="suresh@example.com",
            phone="+919000000001",
            telegram_chat_id=None,
            position=1,
        )
    ]


@router.post(
    "/emergency/contacts",
    response_model=EmergencyContactOut,
    status_code=status.HTTP_201_CREATED,
)
def create_emergency_contact(
    payload: EmergencyContactIn,
    current_user: Annotated[User, Depends(get_current_user)],
) -> EmergencyContactOut:
    """Create an emergency contact (stub)."""
    return EmergencyContactOut(id="contact-stub-1", **payload.model_dump())


@router.put("/emergency/contacts/{contact_id}", response_model=EmergencyContactOut)
def update_emergency_contact(
    contact_id: str,
    payload: EmergencyContactIn,
    current_user: Annotated[User, Depends(get_current_user)],
) -> EmergencyContactOut:
    """Update an emergency contact (stub)."""
    return EmergencyContactOut(id=contact_id, **payload.model_dump())


@router.delete("/emergency/contacts/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_emergency_contact(
    contact_id: str,
    current_user: Annotated[User, Depends(get_current_user)],
) -> Response:
    """Delete an emergency contact (stub)."""
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/emergency/qr", response_model=QrStatusResponse)
def get_emergency_qr(
    current_user: Annotated[User, Depends(get_current_user)],
    download: int | None = Query(default=None),
) -> QrStatusResponse:
    """Return active QR metadata and PNG base64 (stub)."""
    return QrStatusResponse(
        active=True,
        created_at="2026-11-12T10:00:00Z",
        last_scanned_at=None,
        scan_count=0,
        url="http://localhost:5173/e/stub-qr-token",
        qr_png_base64="iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=",
    )


@router.post("/emergency/qr", response_model=QrStatusResponse)
def create_emergency_qr(
    current_user: Annotated[User, Depends(get_current_user)],
) -> QrStatusResponse:
    """Create an emergency QR token if none exists (stub)."""
    return QrStatusResponse(
        active=True,
        created_at="2026-11-12T10:00:00Z",
        last_scanned_at=None,
        scan_count=0,
        url="http://localhost:5173/e/stub-qr-token",
        qr_png_base64="iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=",
    )


@router.post("/emergency/qr/rotate", response_model=QrRotateResponse)
def rotate_emergency_qr(
    current_user: Annotated[User, Depends(get_current_user)],
) -> QrRotateResponse:
    """Rotate the active emergency QR token (stub)."""
    return QrRotateResponse(
        url="http://localhost:5173/e/stub-rotated-qr-token",
        qr_png_base64="iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=",
    )


@router.post("/emergency/test-alert", response_model=TestAlertResponse)
def send_test_alert(
    current_user: Annotated[User, Depends(get_current_user)],
) -> TestAlertResponse:
    """Trigger a test alert (stub)."""
    return TestAlertResponse(
        alert_event_id="alert-stub-1",
        status="sent",
        contact_count=1,
    )


@router.get("/emergency/suggestions", response_model=list[EmergencySuggestionItem])
def list_emergency_suggestions(
    current_user: Annotated[User, Depends(get_current_user)],
) -> list[EmergencySuggestionItem]:
    """List pending emergency profile suggestions (stub)."""
    return [
        EmergencySuggestionItem(
            id="suggestion-stub-1",
            kind="add_medication",
            payload={"name": "Metformin", "dose": "500 mg"},
            reason="Detected in confirmed prescription",
            created_at="2026-11-12T10:00:00Z",
        )
    ]


@router.post(
    "/emergency/suggestions/{suggestion_id}/approve",
    response_model=SuggestionActionResponse,
)
def approve_emergency_suggestion(
    suggestion_id: str,
    current_user: Annotated[User, Depends(get_current_user)],
) -> SuggestionActionResponse:
    """Approve an emergency profile suggestion (stub)."""
    return SuggestionActionResponse(id=suggestion_id, status="approved")


@router.post(
    "/emergency/suggestions/{suggestion_id}/dismiss",
    response_model=SuggestionActionResponse,
)
def dismiss_emergency_suggestion(
    suggestion_id: str,
    current_user: Annotated[User, Depends(get_current_user)],
) -> SuggestionActionResponse:
    """Dismiss an emergency profile suggestion (stub)."""
    return SuggestionActionResponse(id=suggestion_id, status="dismissed")
