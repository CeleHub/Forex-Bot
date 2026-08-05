from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    JSON,
    UniqueConstraint,
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()

# ---------------------------------------------------------------------------
# Core user/role tables
# ---------------------------------------------------------------------------
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String(255), nullable=False, unique=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255))
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    roles = relationship("Role", secondary="user_roles", back_populates="users")
    trading_accounts = relationship("TradingAccount", back_populates="user")
    settings = relationship("UserSetting", back_populates="user")
    notifications = relationship("Notification", back_populates="user")
    risk_settings = relationship("RiskSetting", back_populates="user")
    watchlists = relationship("Watchlist", back_populates="user")

class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), nullable=False, unique=True)
    description = Column(Text)

    users = relationship("User", secondary="user_roles", back_populates="roles")

class UserRole(Base):
    __tablename__ = "user_roles"
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    role_id = Column(Integer, ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True)

# ---------------------------------------------------------------------------
# Broker & trading accounts
# ---------------------------------------------------------------------------
class Broker(Base):
    __tablename__ = "brokers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, unique=True)
    description = Column(Text)
    api_key = Column(String(255))
    api_secret = Column(String(255))
    config_json = Column(JSON)
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)

    accounts = relationship("TradingAccount", back_populates="broker")

class TradingAccount(Base):
    __tablename__ = "trading_accounts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    broker_id = Column(Integer, ForeignKey("brokers.id", ondelete="RESTRICT"), nullable=False)
    external_account_id = Column(String(200), nullable=False)
    name = Column(String(150))
    is_demo = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)

    __table_args__ = (UniqueConstraint("broker_id", "external_account_id", name="uq_broker_external_account"),)

    user = relationship("User", back_populates="trading_accounts")
    broker = relationship("Broker", back_populates="accounts")
    trades = relationship("Trade", back_populates="account")

# ---------------------------------------------------------------------------
# Instruments & market data
# ---------------------------------------------------------------------------
class Instrument(Base):
    __tablename__ = "instruments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    symbol = Column(String(20), nullable=False, unique=True)  # e.g. EURUSD
    base_currency = Column(String(3), nullable=False)
    quote_currency = Column(String(3), nullable=False)
    pip_value = Column(Numeric(12, 8), nullable=False)
    display_name = Column(String(100))
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)

    candles = relationship("OHLC_Candle", back_populates="instrument")
    indicators = relationship("TechnicalIndicator", back_populates="instrument")
    signals = relationship("Signal", back_populates="instrument")
    trades = relationship("Trade", back_populates="instrument")
    ai_history = relationship("AIAnalysisHistory", back_populates="instrument")
    watchlist_items = relationship("WatchlistItem", back_populates="instrument")

class OHLC_Candle(Base):
    __tablename__ = "ohlc_candles"

    instrument_id = Column(Integer, ForeignKey("instruments.id", ondelete="CASCADE"), primary_key=True)
    period = Column(String(20), primary_key=True)  # stored as string like '1m', '5m', '1d'
    timestamp = Column(DateTime(timezone=True), primary_key=True)
    open = Column(Numeric(20, 10), nullable=False)
    high = Column(Numeric(20, 10), nullable=False)
    low = Column(Numeric(20, 10), nullable=False)
    close = Column(Numeric(20, 10), nullable=False)
    volume = Column(Numeric(20, 4))

    instrument = relationship("Instrument", back_populates="candles")

    __table_args__ = (Index("idx_ohlc_candles_instrument_timestamp", "instrument_id", "timestamp"),)

class TechnicalIndicator(Base):
    __tablename__ = "technical_indicators"

    instrument_id = Column(Integer, ForeignKey("instruments.id", ondelete="CASCADE"), primary_key=True)
    period = Column(String(20), primary_key=True)
    timestamp = Column(DateTime(timezone=True), primary_key=True)
    indicator_name = Column(String(50), primary_key=True)
    value = Column(Numeric(20, 10), nullable=False)

    instrument = relationship("Instrument", back_populates="indicators")

# ---------------------------------------------------------------------------
# Economic events
# ---------------------------------------------------------------------------
class EconomicEvent(Base):
    __tablename__ = "economic_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(255), nullable=False)
    url = Column(Text)
    published_at = Column(DateTime(timezone=True), nullable=False)
    country = Column(String(2))
    importance = Column(Integer)  # 1=low, 2=medium, 3=high
    attached_instruments = Column(JSON)
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)

# ---------------------------------------------------------------------------
# AI / Strategy tables
# ---------------------------------------------------------------------------
class AIModel(Base):
    __tablename__ = "ai_models"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    version = Column(String(50), nullable=False)
    description = Column(Text)
    endpoint_url = Column(String(255))
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)

    strategies = relationship("Strategy", back_populates="ai_model")
    analysis_history = relationship("AIAnalysisHistory", back_populates="ai_model")

class Strategy(Base):
    __tablename__ = "strategies"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(150), nullable=False, unique=True)
    description = Column(Text)
    config_json = Column(JSON, nullable=False)
    ai_model_id = Column(Integer, ForeignKey("ai_models.id", ondelete="SET NULL"))
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)

    ai_model = relationship("AIModel", back_populates="strategies")
    signals = relationship("Signal", back_populates="strategy")
    scores = relationship("StrategyScore", back_populates="strategy")

class RiskSetting(Base):
    __tablename__ = "risk_settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    max_drawdown = Column(Numeric(5, 2), nullable=False)
    max_position_size = Column(Numeric(12, 4), nullable=False)
    stop_loss_pct = Column(Numeric(5, 2))
    take_profit_pct = Column(Numeric(5, 2))
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)

    user = relationship("User", back_populates="risk_settings")

class Signal(Base):
    __tablename__ = "signals"

    id = Column(Integer, primary_key=True, autoincrement=True)
    strategy_id = Column(Integer, ForeignKey("strategies.id", ondelete="RESTRICT"), nullable=False)
    instrument_id = Column(Integer, ForeignKey("instruments.id", ondelete="RESTRICT"), nullable=False)
    timestamp = Column(DateTime(timezone=True), nullable=False)
    direction = Column(Integer, nullable=False)  # -1 = sell, 1 = buy
    confidence = Column(Numeric(5, 2), nullable=False)
    generated_by_ai = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)

    __table_args__ = (UniqueConstraint("strategy_id", "instrument_id", "timestamp", name="uq_signal_strategy_instrument_ts"),)

    strategy = relationship("Strategy", back_populates="signals")
    instrument = relationship("Instrument", back_populates="signals")
    trades = relationship("Trade", back_populates="signal")

class Trade(Base):
    __tablename__ = "trades"

    id = Column(Integer, primary_key=True, autoincrement=True)
    account_id = Column(Integer, ForeignKey("trading_accounts.id", ondelete="RESTRICT"), nullable=False)
    signal_id = Column(Integer, ForeignKey("signals.id", ondelete="SET NULL"))
    instrument_id = Column(Integer, ForeignKey("instruments.id", ondelete="RESTRICT"), nullable=False)
    entry_price = Column(Numeric(20, 10), nullable=False)
    exit_price = Column(Numeric(20, 10))
    size = Column(Numeric(12, 4), nullable=False)
    side = Column(Integer, nullable=False)  # -1 sell, 1 buy
    status = Column(String(20), nullable=False)
    opened_at = Column(DateTime(timezone=True), nullable=False)
    closed_at = Column(DateTime(timezone=True))
    pnl = Column(Numeric(20, 10))
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)

    account = relationship("TradingAccount", back_populates="trades")
    signal = relationship("Signal", back_populates="trades")
    instrument = relationship("Instrument", back_populates="trades")

class UserSetting(Base):
    __tablename__ = "user_settings"
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    key = Column(String(100), primary_key=True)
    value_json = Column(JSON)

    user = relationship("User", back_populates="settings")

class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    type = Column(String(50), nullable=False)
    payload = Column(JSON, nullable=False)
    is_read = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)

    user = relationship("User", back_populates="notifications")

    __table_args__ = (Index("idx_notifications_user_unread", "user_id", postgresql_where=~is_read),)

class AIAnalysisHistory(Base):
    __tablename__ = "ai_analysis_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ai_model_id = Column(Integer, ForeignKey("ai_models.id", ondelete="RESTRICT"), nullable=False)
    instrument_id = Column(Integer, ForeignKey("instruments.id", ondelete="RESTRICT"), nullable=False)
    period = Column(String(20), nullable=False)
    timestamp = Column(DateTime(timezone=True), nullable=False)
    prediction = Column(Numeric(5, 2), nullable=False)
    confidence = Column(Numeric(5, 2))
    meta = Column(JSON)
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)

    ai_model = relationship("AIModel", back_populates="analysis_history")
    instrument = relationship("Instrument", back_populates="ai_history")

class StrategyScore(Base):
    __tablename__ = "strategy_scores"

    id = Column(Integer, primary_key=True, autoincrement=True)
    strategy_id = Column(Integer, ForeignKey("strategies.id", ondelete="RESTRICT"), nullable=False)
    period = Column(String(20), nullable=False)
    start_date = Column(DateTime(timezone=True), nullable=False)
    end_date = Column(DateTime(timezone=True), nullable=False)
    sharpe_ratio = Column(Numeric(5, 3))
    total_return = Column(Numeric(7, 3))
    max_drawdown = Column(Numeric(5, 2))
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)

    strategy = relationship("Strategy", back_populates="scores")

class Watchlist(Base):
    __tablename__ = "watchlists"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(150), nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)

    items = relationship("WatchlistItem", back_populates="watchlist")
    user = relationship("User", back_populates="watchlists")

class WatchlistItem(Base):
    __tablename__ = "watchlist_items"

    watchlist_id = Column(Integer, ForeignKey("watchlists.id", ondelete="CASCADE"), primary_key=True)
    instrument_id = Column(Integer, ForeignKey("instruments.id", ondelete="CASCADE"), primary_key=True)
    added_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)

    watchlist = relationship("Watchlist", back_populates="items")
    instrument = relationship("Instrument", back_populates="watchlist_items")

class AuditLog(Base):
    __tablename__ = "audit_log"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    action = Column(String(50), nullable=False)
    object_type = Column(String(50))
    object_id = Column(Integer)
    details = Column(JSON)
    timestamp = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)

    user = relationship("User")

# ---------------------------------------------------------------------------
# Helper: create all tables (used by Alembic autogenerate)
# ---------------------------------------------------------------------------
def init_models():
    return Base
