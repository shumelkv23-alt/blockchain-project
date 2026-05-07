from __future__ import annotations

import json
from pathlib import Path

from .block import Block


class Blockchain:

    def __init__(self, file_path: str = "data/chain.json") -> None:
        self.file_path = Path(file_path)
        self.chain: list[Block] = []
        self._load()

    def _load(self) -> None:
        if self.file_path.exists():
            with open(self.file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            needs_migration = any(
                "data_field_hashes" not in b for b in data["chain"]
            )
            self.chain = [Block.from_dict(b) for b in data["chain"]]
            if needs_migration:
                self._save()
        else:
            self._create_genesis()

    def _create_genesis(self) -> None:
        genesis = Block(
            index=0,
            batch_id="GENESIS",
            participant="system",
            data={},
            previous_hash="0",
        )
        self.chain = [genesis]
        self._save()

    def _save(self) -> None:
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(
                {"chain": [b.to_dict() for b in self.chain]},
                f,
                ensure_ascii=False,
                indent=2,
            )

    def add_block(self, batch_id: str, participant: str, data: dict) -> Block:

        last_block = self.chain[-1]
        new_block = Block(
            index=last_block.index + 1,
            batch_id=batch_id,
            participant=participant,
            data=data,
            previous_hash=last_block.hash,
        )
        self.chain.append(new_block)
        self._save()
        return new_block

    def get_chain(self) -> list[dict]:
        return [b.to_dict() for b in self.chain]

    def get_batch_history(self, batch_id: str) -> list[dict]:
        return [b.to_dict() for b in self.chain if b.batch_id == batch_id]

    def verify_integrity(self) -> dict:

        for i, block in enumerate(self.chain):
            # Проверяем хэш самого блока
            if block.hash != block.calculate_hash():
                tampered = block.find_tampered_field()
                if tampered:
                    error = f"Блок {i}: изменено поле '{tampered}'"
                else:
                    error = f"Блок {i}: хеш не совпадает с вычисленным"
                return {
                    "valid": False,
                    "error": error,
                    "block_index": i,
                    "field_name": tampered,
                }
            # Проверяем связь с предыдущим блоком
            if i > 0 and block.previous_hash != self.chain[i - 1].hash:
                return {
                    "valid": False,
                    "error": f"Блок {i}: previous_hash не совпадает с хешем блока {i - 1}",
                    "block_index": i,
                    "field_name": None,
                }
        return {"valid": True}
