"""Тесты для класса Blockchain."""

import json

from app.blockchain import Blockchain


def test_genesis_created(tmp_path):
    """Новая цепочка начинается с genesis-блока."""
    bc = Blockchain(str(tmp_path / "chain.json"))
    assert len(bc.chain) == 1
    assert bc.chain[0].batch_id == "GENESIS"
    assert bc.chain[0].participant == "system"


def test_add_block_links_hashes(tmp_path):
    """previous_hash нового блока = hash предыдущего."""
    bc = Blockchain(str(tmp_path / "chain.json"))
    block = bc.add_block("B1", "farm", {"location": "Test"})
    assert block.previous_hash == bc.chain[0].hash


def test_chain_persists(tmp_path):
    """Цепочка сохраняется и загружается с диска."""
    path = str(tmp_path / "chain.json")
    bc1 = Blockchain(path)
    bc1.add_block("B1", "farm", {"location": "Test"})

    bc2 = Blockchain(path)
    assert len(bc2.chain) == 2
    assert bc2.chain[1].batch_id == "B1"


def test_verify_valid_chain(tmp_path):
    """Нетронутая цепочка проходит проверку."""
    bc = Blockchain(str(tmp_path / "chain.json"))
    bc.add_block("B1", "farm", {"location": "Test"})
    result = bc.verify_integrity()
    assert result["valid"] is True


def test_verify_detects_tampered_hash(tmp_path):
    """Подмена данных блока обнаруживается."""
    path = str(tmp_path / "chain.json")
    bc = Blockchain(path)
    bc.add_block("B1", "farm", {"location": "Test"})

    # Подменяем данные в файле
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    data["chain"][1]["data"]["location"] = "HACKED"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f)

    bc2 = Blockchain(path)
    result = bc2.verify_integrity()
    assert result["valid"] is False
    assert result["block_index"] == 1


def test_verify_detects_broken_link(tmp_path):
    """Подмена previous_hash обнаруживается."""
    path = str(tmp_path / "chain.json")
    bc = Blockchain(path)
    bc.add_block("B1", "farm", {"location": "A"})
    bc.add_block("B1", "processor", {"location": "B", "temperature": -5})

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    data["chain"][2]["previous_hash"] = "0000000000000000"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f)

    bc2 = Blockchain(path)
    result = bc2.verify_integrity()
    assert result["valid"] is False
    assert result["block_index"] == 2


def test_get_batch_history(tmp_path):
    """Фильтрация по batch_id работает корректно."""
    bc = Blockchain(str(tmp_path / "chain.json"))
    bc.add_block("B1", "farm", {"location": "A"})
    bc.add_block("B2", "farm", {"location": "B"})
    bc.add_block("B1", "processor", {"location": "C", "temperature": 5})

    history = bc.get_batch_history("B1")
    assert len(history) == 2
    assert all(b["batch_id"] == "B1" for b in history)
