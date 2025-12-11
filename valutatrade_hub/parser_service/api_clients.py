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

    @abstractmethod
    def name() -> str:
        pass 

    @abstractmethod
    def get_last_meta(self) -> dict:
        pass

class CoinGeckoClient(BaseApiClient):
    def __init__(self, config: ParserConfig):
        self._url = config.dialer.COINGECKO_URL
        self._timeout = config.dialer.REQUEST_TIMEOUT

        self.currency = config.currency

    def fetch_rates(self):
        cryptos = list(map(
            lambda x: self.currency.CRYPTO_ID_MAP[x], 
            self.currency.CRYPTO_CURRENCIES)
        )
        ids = ','.join(cryptos)
        vs_currencies = ','.join(self.currency.FIAT_CURRENCIES).lower()
        request = self._url + f"?ids={ids}&vs_currencies={vs_currencies}"
        try:
            start = time.time()
            response = requests.get(request, timeout=self._timeout)
            response.raise_for_status()
        except HTTPError as e:
            raise ApiRequestError(f"status: {e.response.status_code}")
        except RequestException as e:
            raise ApiRequestError(e)

        end = time.time()
        request_ms = int((end - start)* 1000)
        etag = response.headers.get('etag')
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
            for fiat, rate in course.items():
                from_to = target_code + "_" + fiat.upper()
                res[from_to] = rate
        return res

    def name(self):
        return "CoinGecko"
    
    def _save_last_meta(self, meta):
        self._meta = meta

    def get_last_meta(self):
        meta = self._meta
        self._meta = None
        return meta
    
class ExchangeRateApiClient(BaseApiClient):
    def __init__(self, config: ParserConfig):
        self._url = config.dialer.EXCHANGERATE_API_URL
        self._key = config.dialer.EXCHANGERATE_API_KEY
        self._timeout = config.dialer.REQUEST_TIMEOUT

        self.currency = config.currency.FIAT_CURRENCIES

    def fetch_rates(self):
        res = {}
        for fiat in self.currency:
            request = self._url + f"/{self._key}/latest/{fiat.lower()}"
            try:
                start = time.time()
                response = requests.get(request, timeout=self._timeout)
                response.raise_for_status()
            except HTTPError as e:
                raise ApiRequestError(f"status: {e.response.status_code}")
            except RequestException as e:
                raise ApiRequestError(e)
            
            parse_response, status = self._parse_response(response.json())
            if isinstance(status, StatusError):
                raise ApiRequestError(status.result())
            end = time.time()
            request_ms = int((end - start)* 1000)
            etag = response.headers.get('etag')
            meta = {
                "raw_id": fiat.lower(),
                "request_ms": request_ms,
                "etag": etag,
                "status_code": 200
            } 
            self._save_last_meta(meta)
            res.update(parse_response)
        return res
    
    def _parse_response(self, response: dict):
        if not isinstance(response, dict):
            raise ValueError("ответ должен быть в формате json")
        res = {}
        req_result = response.get("result", "")
        if req_result != "success":
            return {}, StatusError(response.get("error-type"))
        base_code = response.get("base_code", "")
        conversion_rates = response.get("conversion_rates", {})
        for fiat in self.currency:
            from_to = base_code + "_" + fiat
            rate = conversion_rates.get(fiat, None)
            if rate is None:
                continue
            res[from_to] = rate

        return res, StatusSuccess()
        

    def name(self):
        return "ExchangeRate-API"
    
    def _save_last_meta(self, meta):
        self._meta = meta

    def get_last_meta(self):
        meta = self._meta
        self._meta = None
        return meta

class BaseStatus(ABC):
    def __init__(self):
        pass
    
    @abstractmethod
    def result(self):
        pass

class StatusSuccess(BaseStatus):
    def __init__(self):
        pass

    def result(self):
        return "success"

class StatusError(BaseStatus):
    def __init__(self, message):
        self._message = message

    def result(self):
        return self._message