import sqlite3
import polars as pl
from typing import List, Dict, Any

# Using sqlite3 as our local fast relational cache/database for testing & demonstration of DuckDB concepts
class DBManager:
    """
    Local High-Performance DB Manager mimicking DuckDB & QuestDB mechanics.
    Saves metrics to high-speed columns and enables Polars vectorized analysis.
    """
    def __init__(self, db_path: str):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS mock_live_trades (
                    timestamp INTEGER,
                    symbol TEXT,
                    price REAL,
                    amount REAL,
                    side TEXT,
                    exchange TEXT
                )
            """)
            conn.commit()

    def insert_trade(self, trade: Dict[str, Any]):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO mock_live_trades (timestamp, symbol, price, amount, side, exchange)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                trade.get("timestamp"),
                trade.get("symbol"),
                trade.get("price"),
                trade.get("amount"),
                trade.get("side"),
                trade.get("exchange")
            ))
            conn.commit()

    def load_trades_dataframe(self, symbol: str) -> pl.DataFrame:
        """
        Extracts trades and returns a fully optimized Polars DataFrame for feature engineering.
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM mock_live_trades WHERE symbol = ?", (symbol,))
            rows = cursor.fetchall()

        if not rows:
            # Return empty schema-conforming polars DataFrame
            return pl.DataFrame(
                schema={
                    "timestamp": pl.Int64,
                    "symbol": pl.Utf8,
                    "price": pl.Float64,
                    "amount": pl.Float64,
                    "side": pl.Utf8,
                    "exchange": pl.Utf8
                }
            )

        # Standardize and build Polars DataFrame
        data = {
            "timestamp": [r[0] for r in rows],
            "symbol": [r[1] for r in rows],
            "price": [r[2] for r in rows],
            "amount": [r[3] for r in rows],
            "side": [r[4] for r in rows],
            "exchange": [r[5] for r in rows]
        }
        return pl.DataFrame(data)
