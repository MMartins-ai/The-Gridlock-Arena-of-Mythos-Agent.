"""T022 — Contract tests for auth schemas."""
from datetime import datetime
import pytest
from pydantic import ValidationError

from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserResponse


def test_register_request_valid():
    req = RegisterRequest(username="player1", email="p@example.com", password="Secret123")
    assert req.username == "player1"


def test_register_request_invalid_username_chars():
    with pytest.raises(ValidationError):
        RegisterRequest(username="bad user!", email="p@example.com", password="Secret123")


def test_register_request_username_too_short():
    with pytest.raises(ValidationError):
        RegisterRequest(username="ab", email="p@example.com", password="Secret123")


def test_register_request_invalid_email():
    with pytest.raises(ValidationError):
        RegisterRequest(username="player1", email="notanemail", password="Secret123")


def test_login_request_valid():
    req = LoginRequest(email="p@example.com", password="Secret123")
    assert req.email == "p@example.com"


def test_token_response_bearer_literal():
    token = TokenResponse(access_token="abc", token_type="bearer", expires_in=3600)
    assert token.token_type == "bearer"


def test_token_response_missing_expires_in_fails():
    with pytest.raises(ValidationError):
        TokenResponse(access_token="abc")


def test_user_response_valid():
    user = UserResponse(
        id=1,
        username="player1",
        email="p@example.com",
        is_active=True,
        created_at=datetime(2026, 1, 1),
    )
    assert user.id == 1
    assert user.is_active is True
