import time
from abc import ABC, abstractmethod

import requests
from requests.exceptions import HTTPError, RequestException

from valutatrade_hub.core.exceptions import ApiRequestError
from valutatrade_hub.parser_service.config import ParserConfig


class BaseApiClient(ABC):
    """API Client abstract class
    """
    @abstractmethod
    def fetch_rates() -> dict:
        """Fetch rates from source
        """
        pass
    
    @property
    @abstractmethod
    def name() -> str:
        """Name of source
        """
        pass 

    @abstractmethod
    def get_last_meta(self) -> dict:
        """Last meta of request
        """
        pass

class CoinGeckoClient(BaseApiClient):
    """CoinGecko API Client
    Attributes:
    -----------
    currency: currencies
    config: config of coingecko
    _settings: settings of request
    _meta: meta of last request
    """
    def __init__(self, config: ParserConfig):
        if not isinstance(config, ParserConfig):
            raise TypeError("Неправильный тип конфига парсера")
        
        if not config.currency:
            raise ValueError("Информация о валютах обязательна в конфиге")
        
        self.currency = config.currency
        if not config.dialer or not config.dialer.coingecko:
            raise ValueError("Информация о API обязательна в конфиге")
        self._config = config.dialer.coingecko

        if not config.dialer.settings:
            raise ValueError("Информация о параметрах API обязательна в конфиге")
        self._settings = config.dialer.settings

    def fetch_rates(self) -> dict:
        """Fetch rates from CoinGecko API client
        Save meta-data about request
        """
        cryptos = list(map(
            lambda x: self.currency.CRYPTO_ID_MAP[x], 
            self.currency.CRYPTO_CURRENCIES)
        )
        ids = ','.join(cryptos)
        vs_currencies = ','.join(self.currency.FIAT_CURRENCIES).lower()
        request = self._config.COINGECKO_URL
        request += f"?ids={ids}&vs_currencies={vs_currencies}"
        try:
            start = time.time()
            response = requests.get(request, timeout=self._settings.REQUEST_TIMEOUT)
            response.raise_for_status()
        except HTTPError as e:
            raise ApiRequestError(f"status: {e.response.status_code}")
        except RequestException as e:
            raise ApiRequestError(e)

        end = time.time()
        request_ms = int((end - start)* self._settings.MILLISECOND_MULTI)
        etag = response.headers.get(self._settings.ETAG)
        meta = {
            "raw_id": cryptos,
            "request_ms": request_ms,
            "etag": etag,
            "status_code": 200
        } 
        self._save_last_meta(meta)
        return self._parse_response(response.json())
        
    def _parse_response(self, response: dict) -> dict:
        """Parse raw response to required format
        Parameters:
        -----------
        response: dict
            raw response from CoinGecko
        
        Returns:
        --------
        dict
            required format
        """
        if not isinstance(response, dict):
            raise ValueError("ответ должен быть в формате json")
        res = {}
        for crypto, course in response.items():
            target_code = ""
            for code, name in self.currency.CRYPTO_ID_MAP.items():
                if name == crypto:
                    target_code = code
                    break

            if len(course) == 0:
                raise ApiRequestError("bad request")
            
            for fiat, rate in course.items():
                from_to = target_code + "_" + fiat.upper()
                res[from_to] = rate
        return res

    @property
    def name(self):
        """CoinGecko name"""
        return self._config.COINGECKO
    
    def _save_last_meta(self, meta):
        """Save meta in cache"""
        if not isinstance(meta, dict):
            raise TypeError("Неправильный тип мета")
        self._meta = meta

    def get_last_meta(self):
        """Get meta of last request"""
        meta = self._meta
        self._meta = None
        return meta
    
class ExchangeRateApiClient(BaseApiClient):
    """ExchangeRate-API API Client
    Attributes:
    -----------
    currency: currencies
    config: config of ExchangeRate-API
    _settings: settings of request
    _meta: meta of last request
    """
    def __init__(self, config: ParserConfig):
        if not isinstance(config, ParserConfig):
            raise TypeError("Неправильный тип конфига парсера")
        
        if not config.currency:
            raise ValueError("Информация о валютах обязательна в конфиге")
        self.currency = config.currency

        if not config.dialer or not config.dialer.exchangerate_api:
            raise ValueError("Информация о API обязательна в конфиге")
        self._config = config.dialer.exchangerate_api
        if not config.dialer.settings:
            raise ValueError("Информация о параметрах API обязательна в конфиге")
        self._settings = config.dialer.settings

    def fetch_rates(self) -> dict:
        """Fetch rates from ExchangeRate-API client
        Save meta-data about request
        """
        res = {}
        for fiat in self.currency.FIAT_CURRENCIES:
            request = self._config.EXCHANGERATE_API_URL
            request += f"/{self._config.EXCHANGERATE_API_KEY}/latest/{fiat.lower()}"
            try:
                start = time.time()
                response = requests.get(request, timeout=self._settings.REQUEST_TIMEOUT)
                response.raise_for_status()
            except HTTPError as e:
                raise ApiRequestError(f"status: {e.response.status_code}")
            except RequestException as e:
                raise ApiRequestError(e)
            
            parse_response = self._parse_response(response.json())

            end = time.time()
            request_ms = int((end - start)* self._settings.MILLISECOND_MULTI)
            etag = response.headers.get(self._settings.ETAG)
            meta = {
                "raw_id": fiat.lower(),
                "request_ms": request_ms,
                "etag": etag,
                "status_code": self._settings.SUCCESS_CODE
            } 
            self._save_last_meta(meta)
            res.update(parse_response)
        return res
    
    def _parse_response(self, response: dict) -> dict:
        """Parse raw response to required format
        Parameters:
        -----------
        response: dict
            raw response from Exchangeate-API
        
        Returns:
        --------
        dict
            required format
        """
        if not isinstance(response, dict):
            raise ValueError("ответ должен быть в формате json")
        res = {}
        base_code = response.get("base_code", "")
        conversion_rates = response.get("conversion_rates", {})
        for fiat in self.currency.FIAT_CURRENCIES:
            from_to = base_code + "_" + fiat
            rate = conversion_rates.get(fiat)
            if rate is None:
                continue
            res[from_to] = rate

        return res
        
    @property
    def name(self):
        """Exchangeate-API name"""
        return self._config.EXCHANGERATE_API
    
    def _save_last_meta(self, meta: dict):
        """Save meta in cache"""
        if not isinstance(meta, dict):
            raise TypeError("Неправильный тип мета")
        self._meta = meta

    def get_last_meta(self) -> dict:
        """Get meta of last request"""
        meta = self._meta
        self._meta = None
        return meta

