"""Focused tests for FastAPI entrypoint, CORS, security headers, 1 MB JSON limit, and log redaction."""

import logging

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.deps import get_db
from app.main import MAX_JSON_BODY_BYTES, app, configure_logging
from app.models import Base
from app.security import RedactingFilter, rate_limiter


@pytest.fixture()
def main_client() -> TestClient:
    """TestClient backed by the real FastAPI app and an isolated in-memory SQLite DB."""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(bind=engine, autocommit=False, autoflush=False, expire_on_commit=False)

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    rate_limiter.reset()

    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()
    rate_limiter.reset()
    engine.dispose()


def test_health_and_openapi(main_client: TestClient) -> None:
    for path in ("/health", "/api/health"):
        res = main_client.get(path)
        assert res.status_code == 200
        assert res.json() == {"status": "ok"}

    openapi = main_client.get("/openapi.json")
    assert openapi.status_code == 200
    paths = openapi.json()["paths"]
    assert "/api/auth/register" in paths
    assert "/api/auth/login" in paths
    assert "/api/auth/refresh" in paths
    assert "/api/auth/logout" in paths
    assert "/api/me" in paths
    assert "/health" in paths


def test_auth_router_works_through_main_app(main_client: TestClient) -> None:
    reg = main_client.post(
        "/api/auth/register",
        json={
            "full_name": "Neha Kulkarni",
            "email": "neha@example.com",
            "password": "ValidPassword123!",
            "date_of_birth": "1998-05-10",
            "accepted_prototype_notice": True,
        },
    )
    assert reg.status_code == 201

    login = main_client.post(
        "/api/auth/login",
        json={"email": "neha@example.com", "password": "ValidPassword123!"},
    )
    assert login.status_code == 200
    assert "access_token" in login.json()


def test_cors_allows_configured_origin_and_blocks_others(main_client: TestClient) -> None:
    allowed = main_client.options(
        "/api/auth/login",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "Authorization, Content-Type",
        },
    )
    assert allowed.status_code == 200
    assert allowed.headers.get("access-control-allow-origin") == "http://localhost:5173"
    assert allowed.headers.get("access-control-allow-credentials") == "true"

    disallowed = main_client.get("/health", headers={"Origin": "https://evil.example"})
    assert disallowed.status_code == 200
    assert "access-control-allow-origin" not in disallowed.headers


def test_security_headers_present_and_no_map_domains(main_client: TestClient) -> None:
    res = main_client.get("/health")
    assert res.headers.get("x-content-type-options") == "nosniff"
    assert res.headers.get("x-frame-options") == "DENY"
    assert res.headers.get("referrer-policy") == "no-referrer"
    csp = res.headers.get("content-security-policy", "")
    assert "default-src 'self'" in csp
    assert "cdn.jsdelivr.net" not in csp
    assert "openstreetmap" not in csp.lower()

    docs_res = main_client.get("/docs")
    assert docs_res.status_code == 200
    docs_csp = docs_res.headers.get("content-security-policy", "")
    assert "https://cdn.jsdelivr.net" in docs_csp
    assert "openstreetmap" not in docs_csp.lower()


def test_json_body_limit_rejects_over_1mb_and_allows_multipart(main_client: TestClient) -> None:
    oversized_json = b'{"data":"' + (b"a" * MAX_JSON_BODY_BYTES) + b'"}'
    res = main_client.post(
        "/api/auth/login",
        content=oversized_json,
        headers={"Content-Type": "application/json"},
    )
    assert res.status_code == 413

    # Chunked / no Content-Length oversized JSON must also return 413
    def oversized_chunks():
        yield b'{"data":"'
        yield b"a" * MAX_JSON_BODY_BYTES
        yield b'"}'

    chunked_oversized = main_client.post(
        "/api/auth/login",
        content=oversized_chunks(),
        headers={"Content-Type": "application/json"},
    )
    assert chunked_oversized.status_code == 413

    # Valid JSON (with and without Content-Length) must be received and parsed completely downstream
    def valid_register_chunks():
        yield (
            b'{"full_name":"Rohan Verma","email":"chunked@example.com",'
            b'"password":"ValidPassword123!","date_of_birth":"1992-03-14",'
            b'"accepted_prototype_notice":true}'
        )

    chunked_valid = main_client.post(
        "/api/auth/register",
        content=valid_register_chunks(),
        headers={"Content-Type": "application/json"},
    )
    assert chunked_valid.status_code == 201
    assert chunked_valid.json()["user"]["email"] == "chunked@example.com"

    # Multipart > 1 MB must NOT be rejected with 413 by the JSON body-limit middleware
    big_file = b"x" * (MAX_JSON_BODY_BYTES + 1024)
    multipart_res = main_client.post(
        "/health",
        files={"file": ("test.bin", big_file, "application/octet-stream")},
    )
    assert multipart_res.status_code != 413


def test_logging_redaction_covers_cookies_auth_and_push_endpoints(caplog: pytest.LogCaptureFixture) -> None:
    test_logger = logging.getLogger("app.test_redaction")
    with caplog.at_level(logging.INFO, logger="app.test_redaction"):
        # Attach RedactingFilter to active handlers (including pytest's caplog handler)
        configure_logging()
        configure_logging()
        root_filters = [f for f in logging.getLogger("").filters if isinstance(f, RedactingFilter)]
        assert len(root_filters) == 1
        handler_filters = [f for f in caplog.handler.filters if isinstance(f, RedactingFilter)]
        assert len(handler_filters) == 1

        test_logger.info(
            "Auth failure Authorization: Bearer sec.ret.tok Cookie: refresh_token=abc123 "
            "push=https://fcm.googleapis.com/fcm/send/device123 p256dh=keyA auth=keyB password=mysecret"
        )

    assert len(caplog.records) == 1
    msg = caplog.records[0].message
    assert "sec.ret.tok" not in msg
    assert "abc123" not in msg
    assert "fcm.googleapis.com" not in msg
    assert "keyA" not in msg
    assert "keyB" not in msg
    assert "mysecret" not in msg
