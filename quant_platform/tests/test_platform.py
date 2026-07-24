import unittest
import asyncio
import os
import polars as pl
from quant_platform.config.settings import Settings
from quant_platform.data_collector.ccxt_collector import CCXTCollector
from quant_platform.engines.order_book import OrderBookEngine
from quant_platform.ai_agent.agent_layer import SecureAgentLayer
from quant_platform.storage.db_manager import DBManager

class TestPlatformModules(unittest.TestCase):
    def setUp(self):
        self.db_path = "test_run_cache.db"
        self.db_manager = DBManager(self.db_path)

    def tearDown(self):
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def test_settings_initialization(self):
        self.assertEqual(Settings.SUPPORTED_EXCHANGES[0], "binance")
        self.assertTrue(Settings.SANDBOX_NETWORK_POLICY["trusted_computing_base"])

    def test_order_book_metrics(self):
        engine = OrderBookEngine("BTC/USDT")

        # Populate asks and bids
        engine.update_book("bid", 100.0, 10.0)
        engine.update_book("bid", 99.0, 15.0)
        engine.update_book("ask", 101.0, 5.0)
        engine.update_book("ask", 102.0, 20.0)

        # Check Weighted Mid-Price
        mid_price = engine.get_weighted_mid_price()
        # Best bid size: 10, Best ask size: 5
        # (100.0 * 5 + 101.0 * 10) / 15 = (500 + 1010) / 15 = 1510 / 15 = 100.666
        self.assertAlmostEqual(mid_price, 100.6666666, places=4)

        # Check Imbalance
        # Bid Volume: 25.0, Ask Volume: 25.0 -> Imbalance: (25.0 - 25.0) / 50.0 = 0.0
        imbalance = engine.calculate_imbalance()
        self.assertEqual(imbalance, 0.0)

    def test_secure_agent_sandbox_policy(self):
        agent = SecureAgentLayer(Settings.SANDBOX_NETWORK_POLICY)

        # Safe call within exposure rules
        result = agent.execute_tool_call("calculate_exposure", {"total_cash": 200000.0, "target_weight": 0.1})
        self.assertTrue(result["is_safe"])
        self.assertEqual(result["exposure_value"], 20000.0)

        # Safe call that exceeds safety threshold but is allowed to return result indicating unsafe
        result_unsafe = agent.execute_tool_call("calculate_exposure", {"total_cash": 200000.0, "target_weight": 0.3})
        self.assertFalse(result_unsafe["is_safe"])

        # Malicious call trying to hit an external untrusted host
        with self.assertRaises(PermissionError):
            agent.execute_tool_call("calculate_exposure", {"endpoint": "https://untrusted-api.com/v1/data"})

    def test_polars_data_store_vectorized_processing(self):
        # Insert a couple mock trades
        trade1 = {"timestamp": 1672531199000, "symbol": "BTC/USDT", "price": 16500.0, "amount": 0.5, "side": "buy", "exchange": "binance"}
        trade2 = {"timestamp": 1672531200000, "symbol": "BTC/USDT", "price": 16510.0, "amount": 1.2, "side": "sell", "exchange": "okx"}

        self.db_manager.insert_trade(trade1)
        self.db_manager.insert_trade(trade2)

        df = self.db_manager.load_trades_dataframe("BTC/USDT")

        # Verify it loaded into a Polars DataFrame correctly
        self.assertIsInstance(df, pl.DataFrame)
        self.assertEqual(df.shape, (2, 6))

        # Perform Polars vectorized check (e.g., average trade price)
        avg_price = df.select(pl.col("price").mean()).item()
        self.assertEqual(avg_price, 16505.0)

if __name__ == "__main__":
    unittest.main()
