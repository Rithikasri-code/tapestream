import argparse
import asyncio
import sys
import json
from .models import Venue
from .feed import TapestreamAggregator
from .tui import TapeVisualizer

def main():
    parser = argparse.ArgumentParser(description="Tapestream Multi-Exchange Market Data Aggregator CLI")
    subparsers = parser.add_subparsers(dest="command")

    stream_parser = subparsers.add_parser("live")
    stream_parser.add_argument("--symbols", default="BTCUSDT,ETHUSDT,SOLUSDT")
    stream_parser.add_argument("--venues", default="BINANCE,COINBASE,KRAKEN")
    stream_parser.add_argument("--duration", type=float, default=None)
    stream_parser.add_argument("--max-trades", type=int, default=50)

    bench_parser = subparsers.add_parser("bench")
    bench_parser.add_argument("--count", type=int, default=100000)

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(0)

    if args.command == "live":
        syms = [s.strip() for s in args.symbols.split(",")]
        vens = [Venue(v.strip().upper()) for v in args.venues.split(",")]
        agg = TapestreamAggregator(syms, vens)

        print("-" * 80)
        print("TAPESTREAM // MULTI-EXCHANGE REAL-TIME TRADE TAPE")
        print(f"Tracking: {syms} across {args.venues}")
        print("-" * 80)

        agg.subscribe(lambda trade: print(TapeVisualizer.format_trade_line(trade)))

        try:
            asyncio.run(agg.run_synthetic_stream(duration_sec=args.duration, max_trades=args.max_trades))
        except KeyboardInterrupt:
            pass

        print("-" * 80)
        print(f"Aggregation Session Finished: {agg.trade_count} trades, Total Volume: ${agg.total_volume:,.2f}")

    elif args.command == "bench":
        syms = ["BTCUSDT"]
        vens = [Venue.BINANCE]
        agg = TapestreamAggregator(syms, vens)

        count = 0
        def on_bench_trade(t):
            nonlocal count
            count += 1
        agg.subscribe(on_bench_trade)

        import time
        start = time.perf_counter()
        from .normalizer import MarketDataNormalizer
        for i in range(args.count):
            p = {"s": "BTCUSDT", "p": "65000.50", "q": "0.15", "T": 1700000000000, "m": False, "t": i}
            t = MarketDataNormalizer.normalize_binance_trade(p)
            agg.dispatch(t)
        elapsed = time.perf_counter() - start

        print(f"Throughput: {args.count / elapsed:,.0f} normalized trades/sec (Elapsed: {elapsed:.3f}s)")

if __name__ == "__main__":
    main()
