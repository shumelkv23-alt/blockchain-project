"""Тесты для API-эндпоинтов."""

import pytest
from fastapi.testclient import TestClient

from app.food_tracker import FoodTracker
from app.main import app
from app import routes


@pytest.fixture(autouse=True)
def reset_tracker(tmp_path):
    """Подменяем трекер на временный для каждого теста."""
    original = routes.tracker
    routes.tracker = FoodTracker(str(tmp_path / "chain.json"))
    yield
    routes.tracker = original


@pytest.fixture
def client():
    return TestClient(app)


def test_get_chain_has_genesis(client):
    """Свежее приложение содержит genesis."""
    resp = client.get("/chain")
    assert resp.status_code == 200
    data = resp.json()
    assert data["length"] == 1
    assert data["chain"][0]["batch_id"] == "GENESIS"


def test_post_event_returns_201(client):
    """Добавление события возвращает 201."""
    resp = client.post("/event", json={
        "batch_id": "B1",
        "participant": "farm",
        "data": {"product": "Пшеница", "location": "Test", "weight": 100},
    })
    assert resp.status_code == 201
    assert resp.json()["participant"] == "farm"


def test_post_event_bad_participant(client):
    """Невалидный участник -> 422 (Pydantic validation)."""
    resp = client.post("/event", json={
        "batch_id": "B1",
        "participant": "hacker",
        "data": {"location": "Test"},
    })
    assert resp.status_code == 422


def test_post_event_missing_field(client):
    """Отсутствие обязательного поля -> 400."""
    resp = client.post("/event", json={
        "batch_id": "B1",
        "participant": "farm",
        "data": {"location": "Test"},  # no product, no weight
    })
    assert resp.status_code == 400
    assert "product" in resp.json()["detail"]


def test_get_batch(client):
    """Фильтрация по batch_id через API."""
    client.post("/event", json={
        "batch_id": "B1", "participant": "farm",
        "data": {"product": "Молоко", "location": "A", "weight": 100},
    })
    client.post("/event", json={
        "batch_id": "B2", "participant": "farm",
        "data": {"product": "Яблоки", "location": "B", "weight": 200},
    })

    resp = client.get("/batch/B1")
    assert resp.status_code == 200
    assert resp.json()["length"] == 1


def test_get_batch_not_found(client):
    """Несуществующая партия -> 404."""
    resp = client.get("/batch/NONEXISTENT")
    assert resp.status_code == 404


def test_verify_valid(client):
    """Целостность OK для нетронутой цепочки."""
    client.post("/event", json={
        "batch_id": "B1", "participant": "farm",
        "data": {"product": "Пшеница", "location": "Test", "weight": 100},
    })
    resp = client.get("/verify")
    assert resp.status_code == 200
    assert resp.json()["valid"] is True


def test_full_flow(client):
    """Полный сценарий через API."""
    events = [
        {"batch_id": "W1", "participant": "farm",
         "data": {"product": "Пшеница", "location": "A", "weight": 500}},
        {"batch_id": "W1", "participant": "processor",
         "data": {"product_out": "Мука", "location": "B", "temperature": 22}},
        {"batch_id": "W1", "participant": "logistics",
         "data": {"location": "B", "destination": "Москва", "vehicle": "Рефрижератор"}},
        {"batch_id": "W1", "participant": "store",
         "data": {"location": "D", "temperature": 18, "weight": 490, "price": 89.90}},
    ]
    for event in events:
        resp = client.post("/event", json=event)
        assert resp.status_code == 201

    # Вся цепочка: genesis + 4
    resp = client.get("/chain")
    assert resp.json()["length"] == 5

    # Партия W1: 4 блока
    resp = client.get("/batch/W1")
    assert resp.json()["length"] == 4

    # Целостность OK
    resp = client.get("/verify")
    assert resp.json()["valid"] is True
