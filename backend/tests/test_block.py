"""Тесты для класса Block."""

from app.block import Block


def test_hash_deterministic():
    """Одинаковые данные — одинаковый хэш."""
    b1 = Block(
        index=1, batch_id="B1", participant="farm",
        data={"location": "Test"}, previous_hash="0",
        timestamp="2026-01-01T00:00:00",
    )
    b2 = Block(
        index=1, batch_id="B1", participant="farm",
        data={"location": "Test"}, previous_hash="0",
        timestamp="2026-01-01T00:00:00",
    )
    assert b1.hash == b2.hash


def test_hash_changes_on_data_change():
    """Изменение данных меняет хэш."""
    b1 = Block(
        index=1, batch_id="B1", participant="farm",
        data={"location": "A"}, previous_hash="0",
        timestamp="2026-01-01T00:00:00",
    )
    b2 = Block(
        index=1, batch_id="B1", participant="farm",
        data={"location": "B"}, previous_hash="0",
        timestamp="2026-01-01T00:00:00",
    )
    assert b1.hash != b2.hash


def test_serialization_roundtrip():
    """to_dict → from_dict даёт эквивалентный блок."""
    original = Block(
        index=1, batch_id="B1", participant="farm",
        data={"location": "Test", "weight": 100.0},
        previous_hash="abc123",
    )
    restored = Block.from_dict(original.to_dict())
    assert restored.hash == original.hash
    assert restored.to_dict() == original.to_dict()


def test_timestamp_auto_generated():
    """Timestamp генерируется автоматически."""
    block = Block(
        index=0, batch_id="B1", participant="farm",
        data={}, previous_hash="0",
    )
    assert block.timestamp != ""
    assert "T" in block.timestamp
