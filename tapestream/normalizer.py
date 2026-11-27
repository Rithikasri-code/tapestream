from typing import Dict, Any, Optional
from .models import Venue, TradeSide, NormalizedTrade

class MarketDataNormalizer:
    @staticmethod
    def normalize_binance_trade(payload: Dict[str, Any]) -> NormalizedTrade:
        is_buyer_maker = payload.get("m", False)
        side = TradeSide.SELL if is_buyer_maker else TradeSide.BUY
        return NormalizedTrade(
            trade_id=str(payload.get("a", payload.get("t", ""))),
            symbol=str(payload.get("s", "")).upper(),
            venue=Venue.BINANCE,
            price=float(payload.get("p", 0.0)),
            size=float(payload.get("q", 0.0)),
            side=side,
            timestamp_ms=int(payload.get("T", payload.get("E", 0)))
        )

    @staticmethod
    def normalize_coinbase_trade(payload: Dict[str, Any]) -> NormalizedTrade:
        raw_side = str(payload.get("side", "")).upper()
        side = TradeSide.BUY if raw_side == "BUY" else (TradeSide.SELL if raw_side == "SELL" else TradeSide.UNKNOWN)
        return NormalizedTrade(
            trade_id=str(payload.get("trade_id", payload.get("sequence", ""))),
            symbol=str(payload.get("product_id", "")).replace("-", "").upper(),
            venue=Venue.COINBASE,
            price=float(payload.get("price", 0.0)),
            size=float(payload.get("size", 0.0)),
            side=side,
            timestamp_ms=int(payload.get("time_ms", 0))
        )

    @staticmethod
    def normalize_kraken_trade(payload: Dict[str, Any]) -> NormalizedTrade:
        raw_side = str(payload.get("side", "")).lower()
        side = TradeSide.BUY if raw_side in ("b", "buy") else (TradeSide.SELL if raw_side in ("s", "sell") else TradeSide.UNKNOWN)
        return NormalizedTrade(
            trade_id=str(payload.get("ordertxid", payload.get("id", ""))),
            symbol=str(payload.get("pair", "")).upper(),
            venue=Venue.KRAKEN,
            price=float(payload.get("price", 0.0)),
            size=float(payload.get("volume", 0.0)),
            side=side,
            timestamp_ms=int(payload.get("time_ms", 0))
        )
