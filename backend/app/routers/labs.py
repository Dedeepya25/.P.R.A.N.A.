"""Lab trends router stubs (Day-2 scaffolding; owned by Member C)."""

from typing import Annotated

from fastapi import APIRouter, Depends

from app.deps import get_current_user
from app.models.user import User
from app.schemas.records_labs import (
    LabPointSummary,
    LabReportKeyTest,
    LabReportSummary,
    LabSeriesPoint,
    LabTestSummary,
    LabTrendResponse,
)

router = APIRouter(tags=["labs"])


# Static routes (/labs/tests, /labs/reports) MUST be registered before /labs/{test_key}.
@router.get("/labs/tests", response_model=list[LabTestSummary])
def list_lab_tests(
    current_user: Annotated[User, Depends(get_current_user)],
) -> list[LabTestSummary]:
    """List distinct lab tests with latest readings (stub)."""
    return [
        LabTestSummary(
            test_key="hba1c",
            display_name="HbA1c",
            count=5,
            latest_value=6.8,
            latest_unit="%",
            latest_flag="high",
            latest_date="2026-10-14",
        )
    ]


@router.get("/labs/reports", response_model=list[LabReportSummary])
def list_lab_reports(
    current_user: Annotated[User, Depends(get_current_user)],
) -> list[LabReportSummary]:
    """List confirmed lab report documents (stub)."""
    return [
        LabReportSummary(
            document_id="doc-stub-2",
            date="2026-10-14",
            report_name="Quarterly Diabetes Panel",
            key_tests=[LabReportKeyTest(name="HbA1c", value="6.8", unit="%")],
            status="confirmed",
        )
    ]


@router.get("/labs/{test_key}", response_model=LabTrendResponse)
def get_lab_trend(
    test_key: str,
    current_user: Annotated[User, Depends(get_current_user)],
) -> LabTrendResponse:
    """Return time series and reference range for a lab test (stub)."""
    return LabTrendResponse(
        display_name="HbA1c",
        unit="%",
        ref_low=4.0,
        ref_high=5.6,
        latest=LabPointSummary(value=6.8, date="2026-10-14", flag="high"),
        previous=LabPointSummary(value=7.1, date="2026-07-14", flag="high"),
        delta=-0.3,
        points=[
            LabSeriesPoint(date="2026-07-14", value=7.1, flag="high", document_id="doc-stub-1"),
            LabSeriesPoint(date="2026-10-14", value=6.8, flag="high", document_id="doc-stub-2"),
        ],
    )
