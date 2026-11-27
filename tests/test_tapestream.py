import pytest
from tapestream.models import Venue, TradeSide
from tapestream.normalizer import MarketDataNormalizer
from tapestream.feed import TapestreamAggregator

def test_binance_normalization():
    payload = {
        "s": "BTCUSDT",
        "p": "64520.10",
        "q": "0.085",
        "m": False,
        "T": 1710000000123,
        "t": 98127391
    }
    trade = MarketDataNormalizer.normalize_binance_trade(payload)
    assert trade.venue == Venue.BINANCE
    assert trade.symbol == "BTCUSDT"
    assert trade.price == 64520.10
    assert trade.size == 0.085
    assert trade.side == TradeSide.BUY
    assert trade.trade_id == "98127391"

def test_coinbase_normalization():
    payload = {
        "product_id": "BTC-USD",
        "price": "64525.00",
        "size": "1.25",
        "side": "sell",
        "time_ms": 1710000000456,
        "trade_id": "cb_812739"
    }
    trade = MarketDataNormalizer.normalize_coinbase_trade(payload)
    assert trade.venue == Venue.COINBASE
    assert trade.symbol == "BTCUSD"
    assert trade.price == 64525.00
    assert trade.size == 1.25
    assert trade.side == TradeSide.SELL
    assert trade.trade_id == "cb_812739"

def test_aggregator_dispatch_and_deduplication():
    agg = TapestreamAggregator(["BTCUSDT"], [Venue.BINANCE])
    received = []
    agg.subscribe(lambda t: received.append(t))

    payload = {"s": "BTCUSDT", "p": "65000.0", "q": "1.0", "m": True, "T": 1700000000000, "t": "tx_1"}
    t1 = MarketDataNormalizer.normalize_binance_trade(payload)

    agg.dispatch(t1)
    agg.dispatch(t1)

    assert len(received) == 1
    assert agg.trade_count == 1
    assert agg.total_volume == 65000.0
