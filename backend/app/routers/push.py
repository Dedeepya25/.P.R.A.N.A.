"""Web Push router stubs (Day-2 scaffolding; owned by Member D)."""

from typing import Annotated

from fastapi import APIRouter, Depends, Response, status

from app.deps import get_current_user
from app.models.user import User
from app.schemas.common import StatusResponse
from app.schemas.settings_push import (
    PushSubscribeRequest,
    PushTestResponse,
    PushUnsubscribeRequest,
    VapidPublicKeyResponse,
)

router = APIRouter(tags=["push"])


@router.get("/push/vapid-public-key", response_model=VapidPublicKeyResponse)
def get_vapid_public_key(
    current_user: Annotated[User, Depends(get_current_user)],
) -> VapidPublicKeyResponse:
    """Return VAPID public key for browser push subscription (stub)."""
    return VapidPublicKeyResponse(key="BStubVapidPublicKeyForOpenAPIContractOnly")


@router.post("/push/subscribe", response_model=StatusResponse)
def subscribe_push(
    payload: PushSubscribeRequest,
    current_user: Annotated[User, Depends(get_current_user)],
) -> StatusResponse:
    """Register a browser push subscription (stub)."""
    return StatusResponse(status="subscribed")


@router.delete("/push/subscribe", status_code=status.HTTP_204_NO_CONTENT)
def unsubscribe_push(
    payload: PushUnsubscribeRequest,
    current_user: Annotated[User, Depends(get_current_user)],
) -> Response:
    """Remove a browser push subscription (stub)."""
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/push/test", response_model=PushTestResponse)
def send_test_push(
    current_user: Annotated[User, Depends(get_current_user)],
) -> PushTestResponse:
    """Send a test push notification (stub)."""
    return PushTestResponse(sent=1)
