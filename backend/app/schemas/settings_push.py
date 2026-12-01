"""Settings and Web Push Pydantic schemas matching spec 04_API.md."""

from pydantic import BaseModel


class MealTimes(BaseModel):
    """User meal anchor times."""

    breakfast: str
    lunch: str
    dinner: str
    bedtime: str


class SettingsPayload(BaseModel):
    """GET / PUT /api/settings payload."""

    timezone: str
    meal_times: MealTimes
    push_show_names: bool
    lab_stale_months: int


class VapidPublicKeyResponse(BaseModel):
    """GET /api/push/vapid-public-key response."""

    key: str


class PushSubscriptionKeys(BaseModel):
    """Web Push encryption keys."""

    p256dh: str
    auth: str


class PushSubscribeRequest(BaseModel):
    """POST /api/push/subscribe request body."""

    endpoint: str
    keys: PushSubscriptionKeys
    user_agent: str


class PushUnsubscribeRequest(BaseModel):
    """DELETE /api/push/subscribe request body."""

    endpoint: str


class PushTestResponse(BaseModel):
    """POST /api/push/test response (PROVISIONAL)."""

    sent: int
