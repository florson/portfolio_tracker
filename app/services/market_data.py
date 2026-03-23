from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Protocol


@dataclass(slots=True)
class QuoteResult:
    symbol: str
    price: Decimal
    currency: str
    price_date: date
    captured_at: datetime
    provider: str


class MarketDataProvider(Protocol):
    provider_name: str

    def get_latest_quote(self, symbol: str) -> QuoteResult | None:
        ...


class StubMarketDataProvider:
    provider_name = "stub"

    def get_latest_quote(self, symbol: str) -> QuoteResult | None:
        # Placeholder for a swappable provider implementation.
        return QuoteResult(
            symbol=symbol,
            price=Decimal("0"),
            currency="USD",
            price_date=date.today(),
            captured_at=datetime.now(timezone.utc),
            provider=self.provider_name,
        )

