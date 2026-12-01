"""Settings router stubs (Day-2 scaffolding; owned by Member D)."""

from typing import Annotated

from fastapi import APIRouter, Depends

from app.deps import get_current_user
from app.models.user import User
from app.schemas.settings_push import MealTimes, SettingsPayload

router = APIRouter(tags=["settings"])


@router.get("/settings", response_model=SettingsPayload)
def get_settings_route(
    current_user: Annotated[User, Depends(get_current_user)],
) -> SettingsPayload:
    """Return user settings (stub)."""
    return SettingsPayload(
        timezone="Asia/Kolkata",
        meal_times=MealTimes(
            breakfast="08:00",
            lunch="13:00",
            dinner="20:00",
            bedtime="22:00",
        ),
        push_show_names=False,
        lab_stale_months=6,
    )


@router.put("/settings", response_model=SettingsPayload)
def update_settings_route(
    payload: SettingsPayload,
    current_user: Annotated[User, Depends(get_current_user)],
) -> SettingsPayload:
    """Update user settings (stub)."""
    return payload
