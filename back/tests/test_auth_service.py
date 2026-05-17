from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
from types import SimpleNamespace

import pytest

from fastapi import Request

from logic.service.auth.service import AuthService, AccessTokenRefreshParams
from system.errors import AuthenticationError, ValidationError, NotFoundError
from toolkit.tool.user_auth_jwt_manager.tool import UserAuthJwtManager
from toolkit.tool.sql_db.tool import SqlDb
from logic.entity.user.entity import User
from logic.entity.user_auth_confirm_code.entity import UserAuthConfirmCode
from logic.entity.user_auth_confirm_code_settings.entity import UserAuthConfirmCodeSettings
from logic.catalog.user_auth_confirm_code_reason.catalog import UserAuthReason


class DummyJwtManager:
    def __init__(self, payload=None):
        self.payload = payload or {"user_id": 7, "expires_at": 9999999999, "created_at": 1}
        self.config = SimpleNamespace(access_token_expire_minutes=15, auth_session_expire_days=10)
        self.created = []
        self.validated = []

    async def validate_access_token(self, authorization):
        self.validated.append(authorization)
        return self.payload

    def check_token_expiry(self, payload):
        return None

    async def create_access_token(self, user_id):
        self.created.append(user_id)
        return f"token-{user_id}"


class DummyTx:
    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        return False


class DummyTransactionManager:
    def transaction(self):
        return DummyTx()


class DummyDb:
    def __init__(self):
        self.transaction_manager = DummyTransactionManager()


@dataclass
class DummyUser:
    id: int = 7
    has_access: bool = True
    auth_session_expires_at: datetime | None = None
    auth_email: str = "user@example.com"
    updated: dict | None = None

    async def update_self(self, tx=None, **data):
        self.updated = data
        if "auth_session_expires_at" in data:
            self.auth_session_expires_at = data["auth_session_expires_at"]
        return self


def _install_auth_fakes(monkeypatch, user=None, jwt_manager=None):
    jwt_manager = jwt_manager or DummyJwtManager()
    db = DummyDb()
    user = user or DummyUser()
    monkeypatch.setattr(UserAuthJwtManager, "get_from_container", lambda name: jwt_manager)
    monkeypatch.setattr(SqlDb, "get_from_container", lambda name: db)
    async def fake_get(user_id, tx=None):
        return user if user_id == user.id else None
    monkeypatch.setattr(User, "get", fake_get)
    return jwt_manager, db, user


@pytest.mark.asyncio
async def test_authenticate_request_success(monkeypatch):
    jwt_manager, _, user = _install_auth_fakes(monkeypatch)
    request = SimpleNamespace(headers={"Authorization": "Bearer token"}, state=SimpleNamespace())

    result = await AuthService.authenticate_request(request)

    assert result.is_valid is True
    assert request.state.user is user
    assert jwt_manager.validated == ["Bearer token"]


@pytest.mark.asyncio
async def test_authenticate_request_not_found(monkeypatch):
    _install_auth_fakes(monkeypatch, user=None)
    async def fake_get(user_id, tx=None):
        return None
    monkeypatch.setattr(User, "get", fake_get)
    request = SimpleNamespace(headers={"Authorization": "Bearer token"}, state=SimpleNamespace())

    result = await AuthService.authenticate_request(request)

    assert result.is_valid is False
    assert result.error_message == "Пользователь не найден"


def test_validate_user_session():
    user = DummyUser(has_access=True, auth_session_expires_at=datetime.now(timezone.utc) + timedelta(days=1))
    AuthService.validate_user_session(user)


def test_validate_user_session_denied():
    user = DummyUser(has_access=False)

    with pytest.raises(AuthenticationError):
        AuthService.validate_user_session(user)


def test_validate_user_session_expired():
    user = DummyUser(has_access=True, auth_session_expires_at=datetime.now(timezone.utc) - timedelta(days=1))

    with pytest.raises(AuthenticationError):
        AuthService.validate_user_session(user)


@pytest.mark.asyncio
async def test_refresh_access_token(monkeypatch):
    jwt_manager, _, user = _install_auth_fakes(monkeypatch)
    result = await AuthService.refresh_access_token(AccessTokenRefreshParams(authorization="Bearer token"))

    assert result.access_token == "token-7"
    assert user.updated["auth_session_expires_at"] > datetime.now(timezone.utc)
    assert jwt_manager.created == [7]


@pytest.mark.asyncio
async def test_authenticate_ws_token_success(monkeypatch):
    _install_auth_fakes(monkeypatch)
    result = await AuthService.authenticate_ws_token("token")

    assert result.is_valid is True


@pytest.mark.asyncio
async def test_create_confirm_code(monkeypatch):
    async def fake_get_id_by_code(reason_code, tx=None):
        return 11

    async def fake_get_list(filters, page_count, page_number, tx=None):
        return [
            SimpleNamespace(
                confirm_code_length=4,
                confirm_code_ttl_minutes=10,
                confirm_code_alphabet="ABC",
                sending_max_attempts_count=1,
                sending_cooldown_seconds=1,
                sending_subject="subj",
                verification_max_attempts_count=1,
            )
        ]

    monkeypatch.setattr(UserAuthReason, "get_id_by_code", fake_get_id_by_code)
    monkeypatch.setattr(UserAuthConfirmCodeSettings, "get_list", fake_get_list)
    monkeypatch.setattr("logic.entity.user_auth_confirm_code.code_manager.CodeManager.generate_code", lambda alphabet, length: "ABCD")
    created = {}

    async def fake_create(data, tx=None):
        created.update(data)
        return SimpleNamespace(**data)

    monkeypatch.setattr(UserAuthConfirmCode, "create", fake_create)

    result = await AuthService.create_confirm_code_for_registration("a@b.com", "Alice")

    assert result.confirm_code == "ABCD"
    assert created["reason_id"] == 11


@pytest.mark.asyncio
async def test_create_confirm_code_missing_reason(monkeypatch):
    async def fake_get_id_by_code(reason_code, tx=None):
        return None

    monkeypatch.setattr(UserAuthReason, "get_id_by_code", fake_get_id_by_code)

    with pytest.raises(ValidationError):
        await AuthService.create_confirm_code_for_login("a@b.com", 7)
