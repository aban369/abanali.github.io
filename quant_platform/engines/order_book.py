import time
from typing import Dict, List, Tuple

class OrderBookEngine:
    """
    Sub-millisecond order book processor. Accumulates bid-ask matrices,
    and computes microsecond metrics like Order Book Imbalance (OBI) and Mid-Price.
    """
    def __init__(self, symbol: str):
        self.symbol = symbol
        self.bids: Dict[float, float] = {} # Price -> Size
        self.asks: Dict[float, float] = {} # Price -> Size

    def update_book(self, side: str, price: float, size: float):
        """
        Updates local state book levels.
        """
        target = self.bids if side == "bid" else self.asks
        if size == 0:
            target.pop(price, None)
        else:
            target[price] = size

    def get_weighted_mid_price(self) -> float:
        """
        Computes weighted mid price accounting for level volumes.
        """
        sorted_bids = sorted(self.bids.items(), key=lambda x: x[0], reverse=True)
        sorted_asks = sorted(self.asks.items(), key=lambda x: x[0])

        if not sorted_bids or not sorted_asks:
            return 0.0

        best_bid, best_bid_size = sorted_bids[0]
        best_ask, best_ask_size = sorted_asks[0]

        total_size = best_bid_size + best_ask_size
        if total_size == 0:
            return (best_bid + best_ask) / 2.0

        return (best_bid * best_ask_size + best_ask * best_bid_size) / total_size

    def calculate_imbalance(self) -> float:
        """
        Order Book Imbalance (OBI) calculation: (V_bids - V_asks) / (V_bids + V_asks).
        """
        total_bid_vol = sum(self.bids.values())
        total_ask_vol = sum(self.asks.values())

        total_vol = total_bid_vol + total_ask_vol
        if total_vol == 0:
            return 0.0

        return (total_bid_vol - total_ask_vol) / total_vol
