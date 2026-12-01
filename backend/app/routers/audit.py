"""Audit history router stubs matching spec 04_API.md."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response

from app.deps import get_current_user
from app.models.user import User
from app.schemas.audit import AuditLogItem
from app.schemas.common import PaginatedResponse

router = APIRouter(tags=["audit"])


@router.get("/audit", response_model=PaginatedResponse[AuditLogItem])
def list_audit_logs(
    current_user: Annotated[User, Depends(get_current_user)],
    event_type: str | None = Query(default=None),
    from_date: str | None = Query(default=None, alias="from"),
    to_date: str | None = Query(default=None, alias="to"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=25, ge=1, le=100),
) -> PaginatedResponse[AuditLogItem]:
    """List owner's audit history entries (stub)."""
    return PaginatedResponse[AuditLogItem](
        items=[
            AuditLogItem(
                id="audit-stub-1",
                created_at="2026-11-12T10:00:00Z",
                event_type="login_success",
                actor_type="owner",
                actor_label="Owner",
                details={},
                ip_prefix="127.0",
                result="success",
            )
        ],
        total=1,
        page=page,
        page_size=page_size,
    )


@router.get(
    "/audit/export.csv",
    responses={200: {"content": {"text/csv": {}}}},
)
def export_audit_csv(
    current_user: Annotated[User, Depends(get_current_user)],
    event_type: str | None = Query(default=None),
    from_date: str | None = Query(default=None, alias="from"),
    to_date: str | None = Query(default=None, alias="to"),
) -> Response:
    """Export owner's audit history as CSV (stub)."""
    csv_body = "id,created_at,event_type,actor_type,actor_label,ip_prefix,result\naudit-stub-1,2026-11-12T10:00:00Z,login_success,owner,Owner,127.0,success\n"
    return Response(
        content=csv_body,
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="audit.csv"'},
    )
