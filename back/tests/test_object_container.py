from __future__ import annotations

from datetime import datetime, timedelta

import pytest

from object_container.cleaner import Cleaner
from object_container.models import (
    CategoryInfo,
    ObjectEntry,
    ObjectInfo,
    ObjectKey,
    ObjectMetadata,
    CleanupLogEntry,
)
from object_container.object_container import ObjectContainer
from object_container.statistics import Statistics
from object_container.storage import Storage


def test_object_key_validation():
    assert ObjectKey("a", "1") == ObjectKey("a", "1")
    with pytest.raises(ValueError):
        ObjectKey("", "1")


def test_object_metadata_and_entry():
    metadata = ObjectMetadata(ttl_seconds=1)
    entry = ObjectEntry(instance=object(), metadata=metadata)

    assert entry.metadata.ttl_seconds == 1
    assert not metadata.is_expired()


def test_storage_add_get_remove():
    storage = Storage()
    key = ObjectKey("cat", "1")
    entry = ObjectEntry(instance="x", metadata=ObjectMetadata(ttl_seconds=-1))

    storage.add(key, entry)
    assert storage.get(key) is entry
    assert storage.remove(key) is True
    assert storage.remove(key) is False


def test_storage_add_duplicate_raises():
    storage = Storage()
    key = ObjectKey("cat", "1")
    entry = ObjectEntry(instance="x", metadata=ObjectMetadata(ttl_seconds=-1))
    storage.add(key, entry)

    with pytest.raises(ValueError):
        storage.add(key, entry)


def test_statistics_and_cleaner():
    storage = Storage()
    expired_entry = ObjectEntry(
        instance="x",
        metadata=ObjectMetadata(ttl_seconds=1),
    )
    expired_entry.metadata.last_accessed = datetime.now() - timedelta(seconds=10)
    active_entry = ObjectEntry(instance="y", metadata=ObjectMetadata(ttl_seconds=-1))

    storage.add(ObjectKey("cat", "1"), expired_entry)
    storage.add(ObjectKey("cat", "2"), active_entry)

    cleaner = Cleaner(storage)
    cleaned = cleaner.cleanup_expired_objects()
    stats = Statistics(storage, cleaner)

    assert cleaned == 1
    assert stats.get_container_info()["total_objects"] == 1
    assert stats.get_storage_info()["summary"]["total_categories"] == 1
    assert stats.get_cleaner_info()["cleanup_log"][0]["cleaned_count"] == 1


@pytest.mark.asyncio
async def test_object_container_initialize_and_destroy(monkeypatch):
    instance = ObjectContainer.initialize()
    assert ObjectContainer.get_instance() is instance

    async def fake_stop(self):
        return None

    monkeypatch.setattr(Cleaner, "stop", fake_stop)
    await ObjectContainer.destroy()
    assert ObjectContainer.is_initialized() is False


def test_cleanup_log_entry_and_object_info_to_dict():
    now = datetime.now()
    assert CleanupLogEntry(now, 3).to_dict()["cleaned_count"] == 3
    assert ObjectInfo("1", now, now, 60, now + timedelta(seconds=60)).to_dict()["ttl_seconds"] == 60
    assert CategoryInfo("cat", 1, []).to_dict()["object_count"] == 1
