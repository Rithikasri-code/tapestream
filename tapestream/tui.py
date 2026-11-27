import datetime
from .models import NormalizedTrade, TradeSide

class TapeVisualizer:
    @staticmethod
    def format_trade_line(trade: NormalizedTrade) -> str:
        dt = datetime.datetime.fromtimestamp(trade.timestamp_ms / 1000.0, tz=datetime.timezone.utc)
        ts_str = dt.strftime("%H:%M:%S.%f")[:12]
        side_color = "\033[1;32m" if trade.side == TradeSide.BUY else "\033[1;31m"
        reset = "\033[0m"

        return (
            f"[{ts_str}] "
            f"\033[1;34m{trade.venue.value:<8}\033[0m "
            f"\033[1;37m{trade.symbol:<10}\033[0m "
            f"{side_color}{trade.side.value:<4}{reset} "
            f"{side_color}${trade.price:>10.2f}{reset} x "
            f"\033[1;33m{trade.size:>8.4f}\033[0m "
            f"(${trade.price * trade.size:>11.2f})"
        )
