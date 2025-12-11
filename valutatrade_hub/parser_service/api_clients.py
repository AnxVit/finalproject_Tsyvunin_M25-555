import time
from abc import ABC, abstractmethod

import requests
from requests.exceptions import HTTPError, RequestException

from valutatrade_hub.core.exceptions import ApiRequestError
from valutatrade_hub.parser_service.config import ParserConfig


class BaseApiClient(ABC):
    @abstractmethod
    def fetch_rates() -> dict:
        pass
    
    @property
    @abstractmethod
    def name() -> str:
        pass 

    @abstractmethod
    def get_last_meta(self) -> dict:
        pass

class CoinGeckoClient(BaseApiClient):
    def __init__(self, config: ParserConfig):
        self.currency = config.currency
        self._config = config.dialer.coingecko
        self._settings = config.dialer.settings

    def fetch_rates(self):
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
        request_ms = int((end - start)* self._settings.ETAG)
        etag = response.headers.get(self._settings.ETAG)
        meta = {
            "raw_id": cryptos,
            "request_ms": request_ms,
            "etag": etag,
            "status_code": 200
        } 
        self._save_last_meta(meta)
        return self._parse_response(response.json())
        
    def _parse_response(self, response: dict):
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
        return self._config.COINGECKO
    
    def _save_last_meta(self, meta):
        self._meta = meta

    def get_last_meta(self):
        meta = self._meta
        self._meta = None
        return meta
    
class ExchangeRateApiClient(BaseApiClient):
    def __init__(self, config: ParserConfig):
        self.currency = config.currency
        self._config = config.dialer.exchangerate_api
        self._settings = config.dialer.settings

    def fetch_rates(self):
        res = {}
        for fiat in self.currency:
            request = self._url + f"/{self._key}/latest/{fiat.lower()}"
            try:
                start = time.time()
                response = requests.get(request, timeout=self._settings.REQUEST_TIMEOUT)
                response.raise_for_status()
            except HTTPError as e:
                raise ApiRequestError(f"status: {e.response.status_code}")
            except RequestException as e:
                raise ApiRequestError(e)
            
            parse_response, status = self._parse_response(response.json())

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
    
    def _parse_response(self, response: dict):
        if not isinstance(response, dict):
            raise ValueError("ответ должен быть в формате json")
        res = {}
        base_code = response.get("base_code", "")
        conversion_rates = response.get("conversion_rates", {})
        for fiat in self.currency:
            from_to = base_code + "_" + fiat
            rate = conversion_rates.get(fiat, None)
            if rate is None:
                continue
            res[from_to] = rate

        return res
        
    @property
    def name(self):
        return self._config.EXCHANGERATE_API
    
    def _save_last_meta(self, meta):
        self._meta = meta

    def get_last_meta(self):
        meta = self._meta
        self._meta = None
        return meta

