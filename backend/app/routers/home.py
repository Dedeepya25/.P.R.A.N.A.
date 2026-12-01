"""Home summary and insights router stubs (Day-2 scaffolding; owned by Member C)."""

from typing import Annotated

from fastapi import APIRouter, Depends

from app.deps import get_current_user
from app.models.user import User
from app.schemas.home import (
    HomeCounts,
    HomeSummaryResponse,
    InsightItem,
    LabOverview,
    ReadinessSummary,
)

router = APIRouter(tags=["home"])


@router.get("/home/summary", response_model=HomeSummaryResponse)
def get_home_summary(
    current_user: Annotated[User, Depends(get_current_user)],
) -> HomeSummaryResponse:
    """Return home dashboard summary counts and readiness (stub)."""
    return HomeSummaryResponse(
        counts=HomeCounts(documents=11, confirmed_records=10, needs_review=1),
        lab_overview=LabOverview(within_range=4, out_of_range=1, tests_with_history=5),
        readiness=ReadinessSummary(
            profile=True,
            contact=True,
            qr=True,
            medications=True,
            done=4,
            total=4,
        ),
        pending_suggestions=2,
    )


@router.get("/insights", response_model=list[InsightItem])
def get_insights(
    current_user: Annotated[User, Depends(get_current_user)],
) -> list[InsightItem]:
    """Return rule-based dashboard insights (stub)."""
    return [
        InsightItem(
            id="insight-stub-1",
            severity="info",
            text="HbA1c decreased from 7.1% to 6.8% over the last 3 months.",
            link="/labs",
        )
    ]
