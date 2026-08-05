from abc import ABC, abstractmethod
from typing import Mapping, List, Any
from datetime import datetime

class AbstractProvider(ABC):
    """Base class for market data providers.
    All providers must implement async methods that return JSON‑compatible dicts.
    """

    @abstractmethod
    async def fetch_live(self, symbol: str) -> Mapping[str, Any]:
        """Return the latest price for *symbol*.
        Expected keys: ``price`` (float) and ``timestamp`` (ISO 8601).
        """
        ...

    @abstractmethod
    async def fetch_candles(
        self,
        symbol: str,
        period: str,
        start: datetime,
        end: datetime,
    ) -> List[Mapping[str, Any]]:
        """Return a list of candles for *symbol* between *start* and *end*.
        Each candle dict must contain ``timestamp``, ``open``, ``high``, ``low``, ``close``, ``volume``.
        """
        ...
