from datetime import datetime
from typing import List, Tuple

from valutatrade_hub.core.exceptions import ApiRequestError
from valutatrade_hub.decorators import log_parser
from valutatrade_hub.parser_service.api_clients import BaseApiClient
from valutatrade_hub.parser_service.storage import ExchangeRateDatabase


class RatesUpdater:
    """Rates Updater class
    Update rates from API client and save to database
    Attributes:
    -----------
    _clients: API clients
    _repo: rates repoitory
    """
    def __init__(self, clients: List[BaseApiClient], repo: ExchangeRateDatabase):
        """Initializes RatesUpdater object.
        Parameters:
        -----------
        clients: List[BaseApiClient]
            API clients
        repo: ExchangeRateDatabase
            rates repoitory
        """
        if not isinstance(repo, ExchangeRateDatabase):
            raise TypeError("Неверный тип репозитория")
        self._repo = repo

        if not isinstance(clients, list):
            raise TypeError("Неверный тип клиентов")
        is_instance = all(
            [isinstance(client, BaseApiClient) for client in clients]
        )
        if not is_instance:
            raise TypeError("Неверный тип клиентов")
        self._clients = clients
    
    def run_update(self):
        """Run update process"""
        
        print("INFO: Starting rates update...")
        self._start_update = datetime.now().isoformat()
        self._repo.start_update_rate(self._start_update)
        sum_rates = 0
        is_all_success =  True
        for client in self._clients:
            count_rates = self._business_logic(client)
            if not count_rates:
                is_all_success = False
            else:
                sum_rates += count_rates
        
        if sum_rates != 0:
            print(f"INFO: Writing {sum_rates} rates to data/rates.json...")
            self._repo.finish_update()
        if not is_all_success:
            print("Update completed with errors. Check logs/parser.log for details.")
        else:
            print(f"Update successful. Total rates updated: {sum_rates}."\
                  f"Last refresh: {self._start_update}")

    def run_update_by_source(self, source: str):
        """Run update process by source"""

        if not isinstance(source, str):
            raise TypeError("Неверное тип названия клиента")
        
        self._start_update = datetime.now().isoformat()
        self._repo.start_update_rate(self._start_update)
        sum_rates = 0
        is_success =  True
        is_found = False
        for client in self._clients:
            if client.name == source:
                is_found = True
                count_rates = self._business_logic(client)
                if not count_rates:
                    is_success = False
                else:
                    sum_rates = count_rates
                break
        
        if not is_found:
            raise ValueError("Такой клиент не найден")
        
        if is_success:
            print(f"INFO: Writing {sum_rates} rates to data/rates.json...")
            self._repo.finish_update()
            print(f"Update successful. Total rates updated: {sum_rates}. "\
                  f"Last refresh: {self._start_update}")
        else:
            print("Update completed with errors. Check logs/parser.log for details.")

    @log_parser
    def _business_logic(self, client: BaseApiClient) -> int:
        """Request to API client and save data to repo
        Parameters:
        -----------
        client: BaseApiClient
            API client
        
        Returns:
        --------
        int
            count of fetched rates
        """
        if not client:
            raise ValueError("Клиент не может быть пустым")
        if not isinstance(client, BaseApiClient):
            raise TypeError("Неверный тип API клиента")
        try:
            raw_data = client.fetch_rates()
        except ApiRequestError as e:
            print(f"ERROR: Failed to fetch from {client.name}: {e}.")
            raise e
        
        exchange_rate, rate = self._normalize_data(raw_data, client)
        print(f"INFO: Fetching from {client.name}... OK ({len(rate)} rates)")
        self._repo.add_exchange(exchange_rate)
        self._repo.update_rate(rate)
        return len(rate)

    def _normalize_data(
            self, raw_data: dict, client: BaseApiClient
        ) -> Tuple[dict, dict]:
        """Normilize data to repository
        Parameters:
        -----------
        raw_data: dict
            raw data
        client: BaseApiClient
            API client
        
        Returns:
        --------
        Tuple[dict, dict]
            - exchange rates
            - actual rates
        """
        if not isinstance(raw_data, dict):
            raise TypeError("Неверный тип данных от клиента")
        if not isinstance(client, BaseApiClient):
            raise TypeError("Неверный тип API клиента")
        
        exchange_rate_data = {}
        rate_data = {}
        meta = client.get_last_meta()
        for from_to, rate in raw_data.items():
            from_curr, to_curr = from_to.split("_")
            exchange_rate = {
                "id": from_to + "_" + self._start_update,
                "from_currency": from_curr,
                "to_currency": to_curr,
                "rate": rate,
                "timestamp": self._start_update,
                "source": client.name,
                "meta": {
                    "raw_id": meta.get("raw_id", ""),
                    "request_ms": meta.get("request_ms", 0),
                    "status_code": meta.get("status_code", 200),
                    "etag": meta.get("etag", "")
                }
            }
            exchange_rate_data[from_to] = exchange_rate
            actual_rate = {
                "rate": rate,
                "updated_at": self._start_update,
                "source": client.name
            }
            rate_data[from_to] = actual_rate
        
        return exchange_rate_data, rate_data
