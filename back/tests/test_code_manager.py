from __future__ import annotations

from datetime import datetime, UTC, timedelta
from types import SimpleNamespace

import pytest

from logic.entity.user_auth_confirm_code.code_manager import CodeManager
from system.errors import ValidationError


class DummyEmailSender:
    def __init__(self):
        self.calls = []

    async def send_html_message(self, recipients, subject, html_body):
        self.calls.append((recipients, subject, html_body))


class DummySettings:
    def __init__(self):
        self.sending_max_attempts_count = 2
        self.sending_subject = "subject"
        self.verification_max_attempts_count = 2


def test_generate_code_valid(monkeypatch):
    monkeypatch.setattr("secrets.choice", lambda alphabet: alphabet[0])

    assert CodeManager.generate_code("abc", 4) == "aaaa"


@pytest.mark.parametrize("alphabet,length", [("", 1), ("abc", 0), ("abc", -1)])
def test_generate_code_invalid(alphabet, length):
    with pytest.raises(ValueError):
        CodeManager.generate_code(alphabet, length)


@pytest.mark.asyncio
async def test_send_to_email_uses_defaults_and_sender():
    auth_record = SimpleNamespace(
        expires_at=datetime.now(UTC) + timedelta(minutes=5),
        sending_attempts_count=0,
        confirm_code="1234",
        auth_email="user@example.com",
        reason_id=1,
    )
    sender = DummyEmailSender()
    manager = CodeManager(auth_record)

    await manager.send_to_email(settings=DummySettings(), email_sender=sender)

    assert sender.calls[0][0] == ["user@example.com"]
    assert sender.calls[0][1] == "subject"
    assert "1234" in sender.calls[0][2]


@pytest.mark.asyncio
async def test_send_to_email_expired():
    auth_record = SimpleNamespace(
        expires_at=datetime.now(UTC) - timedelta(minutes=1),
        sending_attempts_count=0,
        confirm_code="1234",
        auth_email="user@example.com",
        reason_id=1,
    )
    manager = CodeManager(auth_record)

    with pytest.raises(ValidationError) as exc:
        await manager.send_to_email(settings=DummySettings(), email_sender=DummyEmailSender())

    assert exc.value.error_code == "CONFIRM_CODE_EXPIRED"


@pytest.mark.asyncio
async def test_verify_code_success():
    auth_record = SimpleNamespace(
        expires_at=datetime.now(UTC) + timedelta(minutes=5),
        verification_attempts_count=0,
        confirm_code="1234",
        reason_id=1,
    )
    manager = CodeManager(auth_record)

    await manager.verify_code(" 1234 ", settings=DummySettings())


@pytest.mark.asyncio
async def test_verify_code_invalid():
    auth_record = SimpleNamespace(
        expires_at=datetime.now(UTC) + timedelta(minutes=5),
        verification_attempts_count=0,
        confirm_code="1234",
        reason_id=1,
    )
    manager = CodeManager(auth_record)

    with pytest.raises(ValidationError) as exc:
        await manager.verify_code("9999", settings=DummySettings())

    assert exc.value.error_code == "INVALID_CONFIRM_CODE"
