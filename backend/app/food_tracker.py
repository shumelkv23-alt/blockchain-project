from __future__ import annotations

from .blockchain import Blockchain


PARTICIPANT_REQUIRED_FIELDS: dict[str, list[str]] = {
    "farm": ["product", "location", "weight"],
    "processor": ["product_out", "location", "temperature"],
    "logistics": ["location", "destination", "vehicle"],
    "store": ["location", "temperature", "weight", "price"],
}


class FoodTracker:

    def __init__(self, file_path: str = "data/chain.json") -> None:
        self.blockchain = Blockchain(file_path)

    def add_event(
        self, batch_id: str, participant: str, data: dict
    ) -> dict:
        
        if participant not in PARTICIPANT_REQUIRED_FIELDS:
            allowed = ", ".join(PARTICIPANT_REQUIRED_FIELDS.keys())
            raise ValueError(
                f"Неизвестный участник '{participant}'. "
                f"Допустимые: {allowed}"
            )

        required = PARTICIPANT_REQUIRED_FIELDS[participant]
        for field_name in required:
            value = data.get(field_name)
            if value is None or value == "":
                raise ValueError(
                    f"Участник '{participant}' требует поле '{field_name}'"
                )

        block = self.blockchain.add_block(batch_id, participant, data)
        return block.to_dict()

    def get_batch(self, batch_id: str) -> list[dict]:
        return self.blockchain.get_batch_history(batch_id)

    def get_full_chain(self) -> list[dict]:
        return self.blockchain.get_chain()

    def verify(self) -> dict:
        return self.blockchain.verify_integrity()
