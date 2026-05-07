from __future__ import annotations

from fastapi import APIRouter, HTTPException

from .food_tracker import FoodTracker
from .models import ChainResponse, EventRequest, VerifyResponse

router = APIRouter()

# Singleton-экземпляр трекера
tracker = FoodTracker()


@router.post("/event", status_code=201)
def add_event(request: EventRequest):
    try:
        block = tracker.add_event(
            batch_id=request.batch_id,
            participant=request.participant.value,
            data=request.data.model_dump(exclude_none=True),
        )
        return block
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/chain", response_model=ChainResponse)
def get_chain():
    chain = tracker.get_full_chain()
    return {"length": len(chain), "chain": chain}


@router.get("/batch/{batch_id}", response_model=ChainResponse)
def get_batch(batch_id: str):
    history = tracker.get_batch(batch_id)
    if not history:
        raise HTTPException(
            status_code=404,
            detail=f"Партия '{batch_id}' не найдена",
        )
    return {"length": len(history), "chain": history}


@router.get("/verify", response_model=VerifyResponse)
def verify_chain():
    tracker.blockchain._load()
    return tracker.verify()
