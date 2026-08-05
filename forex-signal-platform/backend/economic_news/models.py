from sqlalchemy import Column, Integer, String, DateTime, Enum, JSON, Index
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
import enum

Base = declarative_base()

class ImpactLevel(str, enum.Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

class EconomicNews(Base):
    __tablename__ = "economic_news"
    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(255), nullable=False)
    currency = Column(String(10), nullable=False)  # e.g., "EUR", "USD"
    event_time = Column(DateTime(timezone=True), nullable=False, index=True)
    impact = Column(Enum(ImpactLevel), nullable=False, index=True)
    source = Column(String(100), nullable=False)
    raw_data = Column(JSON)  # Preserve original payload for debugging
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)

    __table_args__ = (
        Index("idx_economic_news_currency_time", "currency", "event_time"),
    )
