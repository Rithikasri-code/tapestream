import asyncio
import random
import time
from typing import List, Callable, Optional, Dict
from .models import Venue, TradeSide, NormalizedTrade
from .normalizer import MarketDataNormalizer

class TapestreamAggregator:
    def __init__(self, symbols: List[str], venues: List[Venue]):
        self.symbols = [s.upper() for s in symbols]
        self.venues = venues
        self.subscribers: List[Callable[[NormalizedTrade], None]] = []
        self._running = False
        self._seen_trades = set()
        self.total_volume = 0.0
        self.trade_count = 0

    def subscribe(self, callback: Callable[[NormalizedTrade], None]):
        self.subscribers.append(callback)

    def dispatch(self, trade: NormalizedTrade):
        if trade.trade_id in self._seen_trades:
            return
        if len(self._seen_trades) > 50000:
            self._seen_trades.clear()
        self._seen_trades.add(trade.trade_id)

        self.trade_count += 1
        self.total_volume += (trade.price * trade.size)

        for sub in self.subscribers:
            sub(trade)

    async def run_synthetic_stream(self, duration_sec: Optional[float] = None, max_trades: Optional[int] = None):
        self._running = True
        base_prices = {s: 65000.0 if "BTC" in s else (3500.0 if "ETH" in s else 150.0) for s in self.symbols}
        produced = 0
        start_time = time.time()

        while self._running:
            if duration_sec and (time.time() - start_time) >= duration_sec:
                break
            if max_trades and produced >= max_trades:
                break

            sym = random.choice(self.symbols)
            ven = random.choice(self.venues)
            delta = (random.random() - 0.495) * (base_prices[sym] * 0.001)
            base_prices[sym] = max(1.0, base_prices[sym] + delta)

            size = round(random.uniform(0.01, 2.5), 4)
            side = TradeSide.BUY if random.random() > 0.48 else TradeSide.SELL
            now_ms = int(time.time() * 1000)

            trade = NormalizedTrade(
                trade_id=f"t_{now_ms}_{random.randint(1000, 9999)}",
                symbol=sym,
                venue=ven,
                price=round(base_prices[sym], 2),
                size=size,
                side=side,
                timestamp_ms=now_ms
            )
            self.dispatch(trade)
            produced += 1
            await asyncio.sleep(random.uniform(0.01, 0.08))

    def stop(self):
        self._running = False
