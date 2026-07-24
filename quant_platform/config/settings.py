import os

class Settings:
    """
    Global settings manager. Loads and aggregates configuration parameters
    and connection details for real-time APIs, databases, and LLM services.
    """
    # API & Connection keys
    ALPACAS_API_KEY = os.getenv("ALPACAS_API_KEY", "demo_alpaca_key")
    ALPACAS_API_SECRET = os.getenv("ALPACAS_API_SECRET", "demo_alpaca_secret")
    FRED_API_KEY = os.getenv("FRED_API_KEY", "demo_fred_key")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "demo_openai_key")

    # DB Configuration
    DUCKDB_PATH = os.getenv("DUCKDB_PATH", "platform_cache.db")
    REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))

    # Supported Exchanges
    SUPPORTED_EXCHANGES = ["binance", "okx", "bybit", "coinbase"]

    # Sandboxing policies
    SANDBOX_NETWORK_POLICY = {
        "allowed_hosts": ["api.binance.com", "api.okx.com", "api.alpaca.markets", "api.stlouisfed.org"],
        "max_execution_seconds": 10,
        "trusted_computing_base": True
    }
