from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Literal

class NewsEvent(BaseModel):
    id: int = Field(..., description="Database primary key")
    title: str = Field(..., description="Human‑readable event title")
    currency: str = Field(..., description="Primary currency impacted, e.g. 'EUR'")
    event_time: datetime = Field(..., description="Timestamp of the economic release (UTC)")
    impact: Literal["high", "medium", "low"] = Field(..., description="Impact level as classified by the source")
    source: str = Field(..., description="Name of the data provider")
    raw_data: dict = Field(..., description="Original payload for debugging/audit")

class NewsResponse(BaseModel):
    events: List[NewsEvent] = Field(..., description="List of upcoming events in the query window")
    risk_score: float = Field(..., description="Aggregate risk score weighting high‑impact events more heavily and factoring proximity to now")
