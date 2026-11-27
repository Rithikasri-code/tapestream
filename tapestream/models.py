import enum
from dataclasses import dataclass
from typing import Optional

class Venue(str, enum.Enum):
    BINANCE = "BINANCE"
    COINBASE = "COINBASE"
    KRAKEN = "KRAKEN"

class TradeSide(str, enum.Enum):
    BUY = "BUY"
    SELL = "SELL"
    UNKNOWN = "UNKNOWN"

@dataclass
class NormalizedTrade:
    trade_id: str
    symbol: str
    venue: Venue
    price: float
    size: float
    side: TradeSide
    timestamp_ms: int

@dataclass
class NormalizedTicker:
    symbol: str
    venue: Venue
    bid_price: float
    ask_price: float
    last_price: float
    volume_24h: float
    timestamp_ms: int
