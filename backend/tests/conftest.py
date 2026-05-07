"""Фикстуры для тестов."""

import pytest

from app.food_tracker import FoodTracker


@pytest.fixture
def tmp_chain(tmp_path):
    """Путь к временному файлу цепочки."""
    return str(tmp_path / "test_chain.json")


@pytest.fixture
def tracker(tmp_chain):
    """Экземпляр FoodTracker с временным хранилищем."""
    return FoodTracker(file_path=tmp_chain)
