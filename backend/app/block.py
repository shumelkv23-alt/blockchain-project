from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass
class Block:
   

    index: int
    batch_id: str
    participant: str
    data: dict
    previous_hash: str
    timestamp: str = field(default="")
    hash: str = field(default="")
    data_field_hashes: dict[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.timestamp:
            self.timestamp = datetime.now(timezone.utc).isoformat()
        if not self.data_field_hashes:
            self.data_field_hashes = self._calculate_field_hashes(self.data)
        if not self.hash:
            self.hash = self.calculate_hash()

    @staticmethod
    def _calculate_field_hashes(data: dict) -> dict[str, str]:
        return {
            key: hashlib.sha256(
                f"{key}:{json.dumps(value, ensure_ascii=False, sort_keys=True)}".encode("utf-8")
            ).hexdigest()
            for key, value in data.items()
        }

    def find_tampered_field(self) -> str | None:
        """Возвращает имя изменённого поля или None, если всё совпадает."""
        current = self._calculate_field_hashes(self.data)

        for name, stored_hash in self.data_field_hashes.items():
            if name not in current:
                return name
            if current[name] != stored_hash:
                return name
        for name in current:
            if name not in self.data_field_hashes:
                return name
        return None

    def calculate_hash(self) -> str:
        
        raw = (
            f"{self.index}"
            f"{self.timestamp}"
            f"{self.batch_id}"
            f"{self.participant}"
            f"{json.dumps(self.data, sort_keys=True, ensure_ascii=False)}"
            f"{self.previous_hash}"
        )
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    def to_dict(self) -> dict:
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "batch_id": self.batch_id,
            "participant": self.participant,
            "data": self.data,
            "previous_hash": self.previous_hash,
            "hash": self.hash,
            "data_field_hashes": self.data_field_hashes,
        }

    @classmethod
    def from_dict(cls, d: dict) -> Block:
        return cls(
            index=d["index"],
            batch_id=d["batch_id"],
            participant=d["participant"],
            data=d["data"],
            previous_hash=d["previous_hash"],
            timestamp=d["timestamp"],
            hash=d["hash"],
            data_field_hashes=d.get("data_field_hashes", {}),
        )
