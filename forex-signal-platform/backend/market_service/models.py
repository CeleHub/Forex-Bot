from sqlalchemy import Column, Integer, String, DateTime, Numeric, Index, UniqueConstraint, JSON, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from . import Base  # Assuming Base is defined in backend/models.py

class RawTick(Base):
    __tablename__ = "raw_ticks"
    id = Column(Integer, primary_key=True, autoincrement=True)
    symbol = Column(String, index=True, nullable=False)
    price = Column(Numeric(20, 10), nullable=False)
    timestamp = Column(DateTime(timezone=True), index=True, nullable=False)
    source = Column(String, nullable=False)  # provider name
    __table_args__ = (Index("idx_raw_ticks_symbol_ts", "symbol", "timestamp"),)

class CandleSyncStatus(Base):
    __tablename__ = "candle_sync_status"
    id = Column(Integer, primary_key=True, autoincrement=True)
    symbol = Column(String, nullable=False)
    period = Column(String, nullable=False)
    last_timestamp = Column(DateTime(timezone=True), nullable=False)
    __table_args__ = (UniqueConstraint("symbol", "period", name="uq_candle_sync"),)
