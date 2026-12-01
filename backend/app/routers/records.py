"""Timeline records router stubs (Day-2 scaffolding; owned by Member C)."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response, status

from app.deps import get_current_user
from app.models.user import User
from app.schemas.common import PaginatedResponse
from app.schemas.records_labs import RecordItem, RecordUpdateRequest

router = APIRouter(tags=["records"])


def _example_record(record_id: str = "record-stub-1") -> RecordItem:
    return RecordItem(
        id=record_id,
        document_id="doc-stub-1",
        record_type="prescription_item",
        record_date="2026-10-14",
        doctor_name="Dr. S. Rao",
        clinic_name="City Clinic",
        fields={"drug_name": "Metformin", "strength": "500 mg"},
        confirmed=True,
        edited_by_user=False,
        original_retained=True,
    )


@router.get("/records", response_model=PaginatedResponse[RecordItem])
def list_records(
    current_user: Annotated[User, Depends(get_current_user)],
    record_type: str | None = Query(default=None, alias="type"),
    from_date: str | None = Query(default=None, alias="from"),
    to_date: str | None = Query(default=None, alias="to"),
    q: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=25, ge=1, le=100),
) -> PaginatedResponse[RecordItem]:
    """List confirmed medical records (stub)."""
    return PaginatedResponse[RecordItem](
        items=[_example_record()],
        total=1,
        page=page,
        page_size=page_size,
    )


@router.get("/records/{record_id}", response_model=RecordItem)
def get_record(
    record_id: str,
    current_user: Annotated[User, Depends(get_current_user)],
) -> RecordItem:
    """Get a single confirmed record (stub)."""
    return _example_record(record_id)


@router.put("/records/{record_id}", response_model=RecordItem)
def update_record(
    record_id: str,
    payload: RecordUpdateRequest,
    current_user: Annotated[User, Depends(get_current_user)],
) -> RecordItem:
    """Edit a confirmed record (stub)."""
    return RecordItem(
        id=record_id,
        document_id="doc-stub-1",
        record_type="prescription_item",
        record_date=payload.record_date,
        doctor_name=payload.doctor_name,
        clinic_name=payload.clinic_name,
        fields=payload.fields,
        confirmed=True,
        edited_by_user=True,
        original_retained=True,
    )


@router.delete("/records/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_record(
    record_id: str,
    current_user: Annotated[User, Depends(get_current_user)],
) -> Response:
    """Delete a record (stub)."""
    return Response(status_code=status.HTTP_204_NO_CONTENT)
