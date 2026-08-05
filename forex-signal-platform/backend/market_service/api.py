from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

from .tasks import fetch_history_task, detect_gaps_task

router = APIRouter(prefix="/market", tags=["Market Service"])

class BackfillRequest(BaseModel):
    symbol: str = Field(..., description="Instrument symbol, e.g. EURUSD")
    period: str = Field(..., description="Timeframe, e.g. 1m, 5m, 1h")
    start: datetime = Field(..., description="ISO start datetime")
    end: datetime = Field(..., description="ISO end datetime")

@router.get("/health")
async def health_check():
    return {"status": "ok", "timestamp": datetime.utcnow().isoformat()}

@router.get("/status")
async def status():
    # TODO: implement status reporting from DB
    return {"message": "Status endpoint not yet implemented"}

@router.post("/backfill")
async def backfill(request: BackfillRequest, background_tasks: BackgroundTasks):
    try:
        background_tasks.add_task(
            fetch_history_task,
            request.symbol,
            request.period,
            request.start,
            request.end,
            provider_name="alpha_vantage",
        )
        return {"queued": True, "detail": f"Backfill for {request.symbol}:{request.period} scheduled"}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

@router.post("/detect-gaps")
async def trigger_gap_detection(background_tasks: BackgroundTasks):
    background_tasks.add_task(detect_gaps_task)
    return {"queued": True, "detail": "Gap detection task scheduled"}
