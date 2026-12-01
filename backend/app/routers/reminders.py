"""Reminders router stubs (Day-2 scaffolding; owned by Member D)."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response, status

from app.deps import get_current_user
from app.models.user import User
from app.schemas.common import ReminderTimeOut
from app.schemas.reminders import (
    AdherenceResponse,
    AsNeededItem,
    DoseActionRequest,
    DoseActionResponse,
    ReminderPlanIn,
    ReminderPlanOut,
    RemindersTodayResponse,
    TodayDoseItem,
)

router = APIRouter(tags=["reminders"])


def _example_plan(plan_id: str = "plan-stub-1") -> ReminderPlanOut:
    return ReminderPlanOut(
        id=plan_id,
        record_id="record-stub-1",
        drug_name="Metformin",
        dose_text="500 mg",
        start_date="2026-10-14",
        end_date=None,
        as_needed=False,
        active=True,
        source="prescription",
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


@router.get("/reminders/plans", response_model=list[ReminderPlanOut])
def list_reminder_plans(
    current_user: Annotated[User, Depends(get_current_user)],
) -> list[ReminderPlanOut]:
    """List active reminder plans with resolved dose times (stub)."""
    return [_example_plan()]


@router.post(
    "/reminders/plans",
    response_model=list[ReminderPlanOut],
    status_code=status.HTTP_201_CREATED,
)
def create_reminder_plans(
    payload: list[ReminderPlanIn],
    current_user: Annotated[User, Depends(get_current_user)],
) -> list[ReminderPlanOut]:
    """Create one or more reminder plans (stub)."""
    return [_example_plan(f"plan-stub-{idx + 1}") for idx, _ in enumerate(payload)] or [
        _example_plan()
    ]


@router.put("/reminders/plans/{plan_id}", response_model=ReminderPlanOut)
def update_reminder_plan(
    plan_id: str,
    payload: ReminderPlanIn,
    current_user: Annotated[User, Depends(get_current_user)],
) -> ReminderPlanOut:
    """Replace reminder plan fields and times (stub)."""
    return _example_plan(plan_id)


@router.delete("/reminders/plans/{plan_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_reminder_plan(
    plan_id: str,
    current_user: Annotated[User, Depends(get_current_user)],
) -> Response:
    """Soft-stop a reminder plan (stub)."""
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/reminders/today", response_model=RemindersTodayResponse)
def get_today_reminders(
    current_user: Annotated[User, Depends(get_current_user)],
    target_date: str = Query(default="2026-10-14", alias="date"),
) -> RemindersTodayResponse:
    """Return scheduled doses and as-needed items for a date (stub)."""
    return RemindersTodayResponse(
        doses=[
            TodayDoseItem(
                dose_id="dose-stub-1",
                plan_id="plan-stub-1",
                drug_name="Metformin",
                dose_text="500 mg",
                label="After breakfast",
                scheduled_for="2026-10-14T02:45:00Z",
                status="pending",
                snoozed_until=None,
            )
        ],
        as_needed=[
            AsNeededItem(
                plan_id="plan-stub-2",
                drug_name="Paracetamol",
                dose_text="500 mg",
            )
        ],
    )


@router.post("/reminders/doses/{dose_id}/action", response_model=DoseActionResponse)
def act_on_dose(
    dose_id: str,
    payload: DoseActionRequest,
    current_user: Annotated[User, Depends(get_current_user)],
) -> DoseActionResponse:
    """Mark a dose taken, snoozed, or skipped (stub)."""
    next_status = "snoozed" if payload.action == "snooze" else (
        "taken" if payload.action == "taken" else "skipped"
    )
    return DoseActionResponse(
        dose_id=dose_id,
        status=next_status,
        snoozed_until="2026-10-14T03:00:00Z" if payload.action == "snooze" else None,
    )


@router.get("/reminders/adherence", response_model=AdherenceResponse)
def get_adherence(
    current_user: Annotated[User, Depends(get_current_user)],
    days: int = Query(default=7, ge=1, le=90),
) -> AdherenceResponse:
    """Return dose adherence counts over the requested window (stub)."""
    return AdherenceResponse(taken=12, due=14, days=days)
