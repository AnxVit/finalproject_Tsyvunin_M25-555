import re
from abc import ABC, abstractmethod

from valutatrade_hub.core.exceptions import CurrencyNotFoundError

CURRENCY_FORMAT_REGEX = r'^[A-Z]{2,5}$'

class Currency(ABC):
    """An abstract base class of currencies
    Attributes:
        name: name of currency
        code: code of currency
    """
    def __init__(self, name: str, code: str):
        """Basic currency initialization
        Parameters
        ----------
        code: str
            code of currency
        name: str
            name of currency
        Returns
        -------
        None 

        Raises:
        --------
        TypeError
        ValueError
        """
        if not isinstance(code, str):
            raise TypeError("Неправильный тип code")
        if not isinstance(name, str):
            raise TypeError("Неправильный тип name")
        
        if len(name.strip()) == 0:
            raise ValueError("Имя не может быть пустым")
        
        if not bool(re.match(CURRENCY_FORMAT_REGEX, code)):
            raise ValueError("Неправильный формат кода валюты")
        
        self.name = name
        self.code = code

    @abstractmethod
    def get_display_info(self) -> str:
        """An abstract method for displaying currency information
        """
        pass

class FiatCurrency(Currency):
    """The class of fiat currencies
    Attributes:
        name: name of currency
        code: code of currency
        issuing_country: main country
    Raises:
        TypeError
        ValueError
    """
    def __init__(self, name: str, code: str, issuing_country: str ):
        super().__init__(name, code)
        if not isinstance(issuing_country, str):
            raise TypeError("Неправильный тип страны")
        self.issuing_country = issuing_country #TODO: check use packge

    def get_display_info(self) -> str:
        """Displaying information about the fiat currency
        [FIAT] code - name (Issuing: issuing_country)
        """
        return f'[FIAT] {self.code} - {self.name} (Issuing: {self.issuing_country})'


class CryptoCurrency(Currency):
    """The class of crypto currencies
    Attributes:
        name: name of currency
        code: code of currency
        algorithm: crypto algorithm
        market_cap: market cap
    Raises:
        TypeError
        ValueError
    """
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
        """Displaying information about the crypto currency
        [CRYPTO] code - name (Algo:algorithm, MCAP:Market Cap)
        """
        return f'[CRYPTO] {self.code} - {self.name} ' \
              f'(Algo:{self.algorithm}, MCAP:{self.market_cap})'

_currency_fabric = {}

def init_currecny(currency: Currency):
    """Currency Initialization - factory
    Parameters
    ----------
    currency: Currency
        Currency obj
    Returns
    -------
    None 
    """
    _currency_fabric[currency.code] = currency

def get_currency(code: str) -> Currency:
    """Getting currency by code from the factory
    Parameters
    ----------
    code: str
        code of currency
    Returns
    -------
    Currency   

    Raises
    -------
    CurrencyNotFoundError 
    """
    if not isinstance(code, str):
        raise TypeError("Неверный тип кода валюты")
    if code not in _currency_fabric:
        raise CurrencyNotFoundError(code)

    return _currency_fabric[code]