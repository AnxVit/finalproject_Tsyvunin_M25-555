import os
from dataclasses import dataclass, field
from typing import Dict


@dataclass
class CurrencyConfig:
    # Списки валют
    BASE_CURRENCY: str = "USD"
    FIAT_CURRENCIES: tuple = ("EUR", "GBP", "RUB", "USD")
    CRYPTO_CURRENCIES: tuple = ("BTC", "ETH", "SOL")
    
    CRYPTO_ID_MAP: Dict[str, str] = field(default_factory=lambda: {
        "BTC": "bitcoin",
        "ETH": "ethereum", 
        "SOL": "solana",
    })

    FIAT_ID_MAP: Dict[str, str] = field(default_factory=lambda: {
        "EUR": "euro",
        "GBP": "sterling", 
        "RUB": "RUBLE",
        "USD": "dollar"
    })

@dataclass
class StorageConfig:
    # Пути
    RATES_FILE_PATH: str = "data/rates.json"
    HISTORY_FILE_PATH: str = "data/exchange_rates.json"

@dataclass
class CoinGeckoConfig:
    COINGECKO_URL: str = "https://api.coingecko.com/api/v3/simple/price"
    COINGECKO = "CoinGecko"

@dataclass
class ExchangeRateAPIConfig:
    EXCHANGERATE_API_KEY: str = os.getenv("EXCHANGERATE_API_KEY")
    EXCHANGERATE_API_URL: str = "https://v6.exchangerate-api.com/v6"
    EXCHANGERATE_API = "ExchangeRate-API"

@dataclass
class SettingsConfig:
    REQUEST_TIMEOUT: int = 10 
    SUCCESS_CODE: int = 200
    MILLISECOND_MULTI: int = 1000
    ETAG: str = "etag"

@dataclass
class NetworkConfig:
    coingecko: CoinGeckoConfig = field(default_factory=CoinGeckoConfig)

    exchangerate_api: ExchangeRateAPIConfig = field(
        default_factory=ExchangeRateAPIConfig
    )
    
    settings: SettingsConfig = field(default_factory=SettingsConfig)
    

@dataclass
class ParserConfig:
    dialer: NetworkConfig = field(default_factory=NetworkConfig)

    currency: CurrencyConfig = field(default_factory=CurrencyConfig)

    storage: StorageConfig = field(default_factory=StorageConfig)
