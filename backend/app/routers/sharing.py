"""Doctor sharing router stubs matching spec 04_API.md."""

from typing import Annotated

from fastapi import APIRouter, Depends, Response, status

from app.deps import get_current_user
from app.models.user import User
from app.schemas.records_labs import LabSeriesPoint, RecordItem
from app.schemas.sharing import (
    PublicShareLabSeries,
    PublicShareResponse,
    ShareCreateRequest,
    ShareCreateResponse,
    ShareListItem,
)

router = APIRouter(tags=["sharing"])


@router.post("/shares", response_model=ShareCreateResponse)
def create_share_link(
    payload: ShareCreateRequest,
    current_user: Annotated[User, Depends(get_current_user)],
) -> ShareCreateResponse:
    """Create a scoped doctor share link (stub)."""
    return ShareCreateResponse(
        id="share-stub-1",
        url="http://localhost:5173/s/stub-share-token",
    )


@router.get("/shares", response_model=list[ShareListItem])
def list_share_links(
    current_user: Annotated[User, Depends(get_current_user)],
) -> list[ShareListItem]:
    """List owner's doctor share links (stub)."""
    return [
        ShareListItem(
            id="share-stub-1",
            label="Cardiology Follow-up",
            record_count=2,
            created_at="2026-11-12T10:00:00Z",
            expires_at="2026-11-19T10:00:00Z",
            view_count=1,
            status="active",
        )
    ]


@router.delete("/shares/{share_id}", status_code=status.HTTP_204_NO_CONTENT)
def revoke_share_link(
    share_id: str,
    current_user: Annotated[User, Depends(get_current_user)],
) -> Response:
    """Revoke a doctor share link (stub)."""
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/public/share/{token}", response_model=PublicShareResponse)
def get_public_share(token: str) -> PublicShareResponse:
    """Public doctor view for a share link (stub, unauthenticated)."""
    return PublicShareResponse(
        first_name="Rohan",
        age=34,
        expires_at="2026-11-19T10:00:00Z",
        records=[
            RecordItem(
                id="record-stub-1",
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
        ],
        lab_series=[
            PublicShareLabSeries(
                test_key="hba1c",
                display_name="HbA1c",
                unit="%",
                ref_low=4.0,
                ref_high=5.6,
                points=[
                    LabSeriesPoint(
                        date="2026-10-14",
                        value=7.4,
                        flag="high",
                        document_id="doc-stub-2",
                    )
                ],
            )
        ],
    )
