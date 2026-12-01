"""Public emergency router stubs matching spec 04_API.md (unauthenticated)."""

from fastapi import APIRouter

from app.schemas.common import (
    EmergencyConditionItem,
    EmergencyGuidanceItem,
    EmergencyHeadline,
    EmergencyMedicationItem,
    EmergencyNumbers,
    PublicEmergencyContact,
    PublicEmergencyResponse,
)
from app.schemas.emergency import ScanAlertResponse

router = APIRouter(tags=["public"])


@router.get("/public/emergency/{token}", response_model=PublicEmergencyResponse)
def get_public_emergency(token: str) -> PublicEmergencyResponse:
    """Return fixed public emergency view for a QR token (stub)."""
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


@router.post("/public/emergency/{token}/scan", response_model=ScanAlertResponse)
def trigger_public_emergency_scan(token: str) -> ScanAlertResponse:
    """Trigger scan alert email on first emergency page load (stub)."""
    return ScanAlertResponse(
        alert_event_id="alert-stub-1",
        status="sent",
        notified_at="2026-11-12T10:00:05Z",
        contact_count=1,
    )


@router.post("/public/emergency/{token}/retry-alert", response_model=ScanAlertResponse)
def retry_public_emergency_alert(token: str) -> ScanAlertResponse:
    """Retry a failed scan alert (stub)."""
    return ScanAlertResponse(
        alert_event_id="alert-stub-2",
        status="sent",
        notified_at="2026-11-12T10:01:00Z",
        contact_count=1,
    )
