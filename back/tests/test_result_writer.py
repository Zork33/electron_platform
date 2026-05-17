from __future__ import annotations

from datetime import datetime, UTC
from types import SimpleNamespace

import pytest

from logic.entity.user_auth_confirm_code.result_writer import ResultWriter


class DummyAuthRecord:
    def __init__(self, history=None):
        self.history = history
        self.sending_attempts_count = 0
        self.verification_attempts_count = 0
        self.update_calls = []

    async def update_self(self, tx=None, **data):
        self.update_calls.append(data)
        for key, value in data.items():
            setattr(self, key, value)
        return self


def test_history_entries_and_build():
    record = DummyAuthRecord(
        history='[{"action":"send","timestamp":"2024-01-01T00:00:00+00:00","ok":true,"error_message":null}]'
    )
    writer = ResultWriter(record)

    entries = writer.history_entries
    assert len(entries) == 1
    assert entries[0].action == "send"

    updated = writer.build_history_with_new_entry("verify", "2024-01-02T00:00:00+00:00", False, "bad")
    assert "verify" in updated


def test_history_entries_invalid_json():
    writer = ResultWriter(DummyAuthRecord(history="not-json"))
    assert writer.history_entries == []


@pytest.mark.asyncio
async def test_result_writer_methods():
    record = DummyAuthRecord()
    writer = ResultWriter(record)

    await writer.sending_result(True)
    await writer.verification_result(False, "wrong")
    await writer.user_creation_result(True, user_id=7)
    await writer.access_token_result(False, "nope")

    assert record.sending_attempts_count == 1
    assert record.verification_attempts_count == 1
    assert record.user_id == 7
    assert record.access_token_error == "nope"
    assert len(record.update_calls) == 4
