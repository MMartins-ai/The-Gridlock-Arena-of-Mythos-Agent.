"""T023-T024 — Unit tests for AuthService (hash/verify, JWT)."""
import pytest
from unittest.mock import AsyncMock, MagicMock
from fastapi import HTTPException

from app.services.auth_service import AuthService


# --- password helpers ---

def test_hash_and_verify_password():
    hashed = AuthService.hash_password("my_secret")
    assert hashed != "my_secret"
    assert AuthService.verify_password("my_secret", hashed)


def test_verify_wrong_password():
    hashed = AuthService.hash_password("correct")
    assert not AuthService.verify_password("wrong", hashed)


# --- JWT ---

def test_create_and_decode_token():
    token = AuthService.create_access_token(42)
    assert isinstance(token, str)
    payload = AuthService.decode_token(token)
    assert payload is not None
    assert payload["sub"] == "42"


def test_decode_invalid_token_returns_none():
    payload = AuthService.decode_token("not.a.valid.token")
    assert payload is None


# --- register ---

@pytest.mark.asyncio
async def test_register_duplicate_email_raises():
    repo = MagicMock()
    repo.get_by_email = AsyncMock(return_value=MagicMock())  # already exists
    repo.get_by_username = AsyncMock(return_value=None)

    from app.schemas.auth import RegisterRequest
    req = RegisterRequest(username="player1", email="p@example.com", password="Secret123")
    service = AuthService(repo)
    with pytest.raises(HTTPException) as exc_info:
        await service.register(req)
    assert exc_info.value.status_code == 409


@pytest.mark.asyncio
async def test_register_duplicate_username_raises():
    repo = MagicMock()
    repo.get_by_email = AsyncMock(return_value=None)
    repo.get_by_username = AsyncMock(return_value=MagicMock())  # already exists

    from app.schemas.auth import RegisterRequest
    req = RegisterRequest(username="player1", email="p@example.com", password="Secret123")
    service = AuthService(repo)
    with pytest.raises(HTTPException) as exc_info:
        await service.register(req)
    assert exc_info.value.status_code == 409


# --- login ---

@pytest.mark.asyncio
async def test_login_wrong_email_raises():
    repo = MagicMock()
    repo.get_by_email = AsyncMock(return_value=None)

    service = AuthService(repo)
    with pytest.raises(HTTPException) as exc_info:
        await service.login("x@example.com", "Secret123")
    assert exc_info.value.status_code == 401


@pytest.mark.asyncio
async def test_login_wrong_password_raises():
    repo = MagicMock()
    user = MagicMock()
    user.hashed_password = AuthService.hash_password("correct")
    user.is_active = True
    repo.get_by_email = AsyncMock(return_value=user)

    service = AuthService(repo)
    with pytest.raises(HTTPException) as exc_info:
        await service.login("p@example.com", "wrong")
    assert exc_info.value.status_code == 401
