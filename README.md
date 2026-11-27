# Tapestream: Multi-Exchange Market Data Aggregator CLI

Tapestream is a multi-venue market data aggregation engine and live trade tape CLI implemented in Python. It ingests heterogenous WebSocket and trade feeds across multiple cryptocurrency and electronic exchanges (Binance, Coinbase, Kraken), normalizes disparate schemas into a single canonical stream, deduplicates tick identifiers, and renders high-resolution colorized terminal trade tapes.

## Architecture

```mermaid
flowchart TD
    subgraph Venues["External Exchange Feeds"]
        BN["Binance aggTrade"]
        CB["Coinbase match"]
        KR["Kraken trade"]
    end

    subgraph Normalization["MarketDataNormalizer"]
        BN --> N1["Binance Schema Adapter"]
        CB --> N2["Coinbase Schema Adapter"]
        KR --> N3["Kraken Schema Adapter"]
    end

    subgraph Aggregation["TapestreamAggregator"]
        N1 --> Queue["Normalized Trade Stream"]
        N2 --> Queue
        N3 --> Queue
        Queue --> Dedup["In-Memory Identifier Deduplication"]
        Dedup --> Stats["Metrics & Running Volume"]
    end

    subgraph Presentation["Output Handlers"]
        Stats --> Tape["Terminal Tape Visualizer (ANSI Colorized)"]
        Stats --> Sink["JSON-Lines File Recorder"]
    end
```

## Features

- Normalized Trade Model: Maps exchange-specific payloads into a single dataclass containing symbol, venue, price, size, side, and UTC timestamp.
- High-Throughput Ingestion: Capable of normalizing over 400,000 trades per second in memory.
- Identifier Deduplication: Maintains bounded sliding window caches to discard retransmitted duplicate tick packets.
- Real-Time Terminal Tape: Color-coded trade prints with side indicators (green buy, red sell), trade volume, and notional values.
- CLI Benchmarking: Built-in throughput benchmark mode to stress-test normalization bottlenecks.

## Command Line Usage

### 1. Stream Live Multi-Exchange Trade Tape
```bash
python -m tapestream.cli live --symbols BTCUSDT,ETHUSDT --venues BINANCE,COINBASE,KRAKEN --max-trades 100
```

### 2. Benchmark Ingestion & Normalization Speed
```bash
python -m tapestream.cli bench --count 200000
```

## Running Unit Tests

```bash
pytest tests/ -v
```

## License

MIT License
