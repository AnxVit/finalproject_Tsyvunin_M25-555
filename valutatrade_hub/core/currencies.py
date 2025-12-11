import re
from abc import ABC, abstractmethod

from valutatrade_hub.core.exceptions import CurrencyNotFoundError

CURRENCY_FORMAT_REGEX = r'^[A-Z]{2,5}$'

class Currency(ABC):
    def __init__(self, name: str, code: str):
        if not isinstance(code, str):
            raise TypeError("Неправильный тип code")
        if not isinstance(name, str):
            raise TypeError("Неправильный тип name")
        
        if len(name) == 0:
            raise ValueError("Имя не может быть пустым")
        
        if not bool(re.match(CURRENCY_FORMAT_REGEX, code)):
            raise ValueError("Неправильный формат кода валюты")
        
        self.name = name
        self.code = code

    @abstractmethod
    def get_display_info(self) -> str:
        pass

class FiatCurrency(Currency):
    def __init__(self, name: str, code: str, issuing_country: str ):
        super().__init__(name, code)
        if not isinstance(issuing_country, str):
            raise TypeError("Неправильный тип страны")
        self.issuing_country = issuing_country

    def get_display_info(self) -> str:
        print(f'[FIAT] {self.code} - {self.name} (Issuing: {self.issuing_country})')


class CryptoCurrency(Currency):
    def __init__(self, name: str, code: str, algorithm: str, market_cap: float):
        super().__init__(name, code)
        if not isinstance(algorithm, str):
            raise TypeError("Неправильный тип алгоритма")
        if not isinstance(market_cap, float):
            raise TypeError("Неправильный тип капитализации")
        
        if market_cap < 0:
            raise ValueError("Market cap не может быть меньше нуля")
        self.algorithm = algorithm
        self.market_cap = market_cap

    def get_display_info(self) -> str:
        print(f'[CRYPTO] {self.code} - {self.name} ' \
              f'(Algo:{self.algorithm}, MCAP:{self.market_cap})')

_currency_fabric = {}

def init_currecny(currency: Currency):
    _currency_fabric[currency.code] = currency

def get_currency(code: str) -> Currency:
    if code not in _currency_fabric:
        raise CurrencyNotFoundError(code)

    return _currency_fabric[code]