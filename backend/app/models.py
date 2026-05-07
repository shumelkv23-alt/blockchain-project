from __future__ import annotations

from enum import Enum

from pydantic import BaseModel


class ParticipantEnum(str, Enum):

    farm = "farm"
    processor = "processor"
    logistics = "logistics"
    store = "store"


class EventData(BaseModel):

    # Общие
    location: str | None = None
    description: str | None = None

    # Ферма
    product: str | None = None
    weight: float | None = None

    # Переработчик
    product_out: str | None = None
    temperature: float | None = None
    weight_in: float | None = None
    weight_out: float | None = None

    # Логистика
    destination: str | None = None
    vehicle: str | None = None

    # Магазин
    price: float | None = None
    shelf_life: str | None = None


class EventRequest(BaseModel):

    batch_id: str
    participant: ParticipantEnum
    data: EventData


class BlockResponse(BaseModel):

    index: int
    timestamp: str
    batch_id: str
    participant: str
    data: dict
    previous_hash: str
    hash: str


class ChainResponse(BaseModel):

    length: int
    chain: list[BlockResponse]


class VerifyResponse(BaseModel):

    valid: bool
    error: str | None = None
    block_index: int | None = None
    field_name: str | None = None
