"""Тесты для класса FoodTracker."""

import pytest


def test_add_event_farm(tracker):
    """Ферма: валидное событие добавляется."""
    result = tracker.add_event("B1", "farm", {
        "product": "Пшеница",
        "location": "Краснодар",
        "weight": 500.0,
    })
    assert result["participant"] == "farm"
    assert result["batch_id"] == "B1"


def test_add_event_all_participants(tracker):
    """Все четыре типа участников работают."""
    tracker.add_event("B1", "farm", {
        "product": "Пшеница", "location": "A", "weight": 100,
    })
    tracker.add_event("B1", "processor", {
        "product_out": "Мука", "location": "B", "temperature": 22,
    })
    tracker.add_event("B1", "logistics", {
        "location": "B", "destination": "Москва", "vehicle": "Рефрижератор",
    })
    tracker.add_event("B1", "store", {
        "location": "D", "temperature": 4, "weight": 95, "price": 89.90,
    })
    chain = tracker.get_full_chain()
    # genesis + 4 events
    assert len(chain) == 5


def test_invalid_participant(tracker):
    """Неизвестный участник вызывает ValueError."""
    with pytest.raises(ValueError, match="Неизвестный участник"):
        tracker.add_event("B1", "hacker", {"location": "X"})


def test_missing_required_field_farm(tracker):
    """Ферма без product вызывает ValueError."""
    with pytest.raises(ValueError, match="требует поле 'product'"):
        tracker.add_event("B1", "farm", {"location": "A", "weight": 100})


def test_missing_required_field_store(tracker):
    """Магазин без price вызывает ValueError."""
    with pytest.raises(ValueError, match="требует поле 'price'"):
        tracker.add_event("B1", "store", {
            "location": "A", "temperature": 4, "weight": 50,
        })


def test_missing_required_field_logistics(tracker):
    """Логист без destination вызывает ValueError."""
    with pytest.raises(ValueError, match="требует поле 'destination'"):
        tracker.add_event("B1", "logistics", {
            "location": "A", "vehicle": "Фура",
        })


def test_get_batch_filters(tracker):
    """Фильтрация по batch_id."""
    tracker.add_event("B1", "farm", {
        "product": "Молоко", "location": "A", "weight": 100,
    })
    tracker.add_event("B2", "farm", {
        "product": "Яблоки", "location": "B", "weight": 200,
    })
    tracker.add_event("B1", "processor", {
        "product_out": "Сыр", "location": "C", "temperature": 5,
    })

    batch = tracker.get_batch("B1")
    assert len(batch) == 2
    assert all(b["batch_id"] == "B1" for b in batch)


def test_get_batch_not_found(tracker):
    """Несуществующая партия — пустой список."""
    result = tracker.get_batch("NONEXISTENT")
    assert result == []


def test_full_scenario_farm_to_store(tracker):
    """Полный сценарий: от фермы до магазина."""
    tracker.add_event("WHEAT-001", "farm", {
        "product": "Пшеница",
        "location": "Краснодарский край",
        "weight": 500.0,
        "description": "Сбор урожая",
    })
    tracker.add_event("WHEAT-001", "processor", {
        "product_out": "Мука высшего сорта",
        "location": "Мукомольный завод",
        "temperature": 22.0,
        "weight_in": 500.0,
        "weight_out": 450.0,
        "description": "Помол в муку",
    })
    tracker.add_event("WHEAT-001", "logistics", {
        "location": "Краснодар",
        "destination": "Москва, склад №7",
        "vehicle": "Рефрижератор",
        "temperature": -5.0,
        "description": "Доставка 2 дня",
    })
    tracker.add_event("WHEAT-001", "store", {
        "location": "Магазин 'Продукты'",
        "temperature": 18.0,
        "weight": 450.0,
        "price": 89.90,
        "shelf_life": "до 2026-08-01",
        "description": "Приёмка товара",
    })

    chain = tracker.get_full_chain()
    assert len(chain) == 5  # genesis + 4

    batch = tracker.get_batch("WHEAT-001")
    assert len(batch) == 4

    result = tracker.verify()
    assert result["valid"] is True
