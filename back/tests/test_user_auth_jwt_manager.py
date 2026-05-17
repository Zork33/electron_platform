from __future__ import annotations

from datetime import datetime, timezone, timedelta
from types import SimpleNamespace

import pytest

from system.errors import AuthenticationError
from toolkit.tool.user_auth_jwt_manager.tool import UserAuthJwtManager
from object_container.object_container import ObjectContainer


class DummyContainerStorage:
    def add(self, key, entry):
        return None

    def add_or_update(self, key, entry):
        return None

    def remove(self, key):
        return True

    def get(self, key):
        return None


@pytest.fixture(autouse=True)
def _stub_object_container(monkeypatch):
    monkeypatch.setattr(
        ObjectContainer,
        "get_instance",
        classmethod(lambda cls: SimpleNamespace(storage=DummyContainerStorage())),
    )


class DummyJwtEncoder:
    def __init__(self, payload=None):
        self.payload = payload
        self.encoded_payloads = []
        self.decoded_tokens = []

    async def encode_token(self, payload):
        self.encoded_payloads.append(payload)
        return "encoded-token"

    async def decode_token(self, token):
        self.decoded_tokens.append(token)
        return self.payload


@pytest.mark.asyncio
async def test_create_access_token_builds_payload():
    encoder = DummyJwtEncoder()
    config = SimpleNamespace(access_token_expire_minutes=15)
    manager = UserAuthJwtManager("jwt-manager", encoder, config)

    token = await manager.create_access_token(42)

    assert token == "encoded-token"
    assert encoder.encoded_payloads[0]["user_id"] == 42
    assert encoder.encoded_payloads[0]["expires_at"] > encoder.encoded_payloads[0]["created_at"]


@pytest.mark.asyncio
async def test_validate_access_token_success():
    encoder = DummyJwtEncoder({"user_id": 42, "expires_at": 123, "created_at": 1})
    manager = UserAuthJwtManager("jwt-manager", encoder, SimpleNamespace(access_token_expire_minutes=15))

    payload = await manager.validate_access_token("Bearer abc")

    assert payload["user_id"] == 42
    assert encoder.decoded_tokens == ["abc"]


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "authorization, payload, error_code",
    [
        (None, None, "TOKEN_NOT_FOUND"),
        ("abc", None, "INVALID_TOKEN_FORMAT"),
        ("Basic abc", None, "INVALID_TOKEN_FORMAT"),
        ("Bearer abc", None, "INVALID_TOKEN"),
        ("Bearer abc", {"user_id": 42}, "TOKEN_MISSING_EXPIRY"),
        ("Bearer abc", {"expires_at": 123}, "TOKEN_MISSING_USER_ID"),
    ],
)
async def test_validate_access_token_errors(authorization, payload, error_code):
    encoder = DummyJwtEncoder(payload)
    manager = UserAuthJwtManager("jwt-manager", encoder, SimpleNamespace(access_token_expire_minutes=15))

    with pytest.raises(AuthenticationError) as exc:
        await manager.validate_access_token(authorization)

    assert exc.value.error_code == error_code


def test_check_token_expiry():
    manager = UserAuthJwtManager("jwt-manager", DummyJwtEncoder(), SimpleNamespace(access_token_expire_minutes=15))
    future = int((datetime.now(timezone.utc) + timedelta(minutes=5)).timestamp())
    manager.check_token_expiry({"expires_at": future})


def test_check_token_expiry_raises():
    manager = UserAuthJwtManager("jwt-manager", DummyJwtEncoder(), SimpleNamespace(access_token_expire_minutes=15))
    past = int((datetime.now(timezone.utc) - timedelta(minutes=5)).timestamp())

    with pytest.raises(AuthenticationError) as exc:
        manager.check_token_expiry({"expires_at": past})

    assert exc.value.error_code == "TOKEN_EXPIRED"
