from datetime import datetime
from typing import List

from valutatrade_hub.core.exceptions import ApiRequestError
from valutatrade_hub.decorators import log_parser
from valutatrade_hub.parser_service.api_clients import BaseApiClient
from valutatrade_hub.parser_service.storage import ExchageRateDatabase


class RatesUpdater:
    def __init__(self, clients: List[BaseApiClient], repo: ExchageRateDatabase):
        self._repo = repo
        self._clients = clients
    
    def run_update(self):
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

    def run_update_by_source(self, source):
        self._start_update = datetime.now().isoformat()
        self._repo.start_update_rate(self._start_update)
        sum_rates = 0
        is_success =  True
        for client in self._clients:
            if client.name() == source:
                count_rates = self._business_logic(client)
                if not count_rates:
                    is_success = False
                else:
                    sum_rates = count_rates
                break

        if is_success:
            print(f"INFO: Writing {sum_rates} rates to data/rates.json...")
            self._repo.finish_update()
            print(f"Update successful. Total rates updated: {sum_rates}. "\
                  f"Last refresh: {self._start_update}")
        else:
            print("Update completed with errors. Check logs/parser.log for details.")

    @log_parser
    def _business_logic(self, client: BaseApiClient):
        try:
            raw_data = client.fetch_rates()
        except ApiRequestError as e:
            print(f"ERROR: Failed to fetch from {client.name()}: {e}.")
            raise e
        
        exchange_rate, rate = self._normalize_data(raw_data, client)
        print(f"INFO: Fetching from {client.name()}... OK ({len(rate)} rates)")
        self._repo.add_exchange(exchange_rate)
        self._repo.update_rate(rate)
        return len(rate)

    def _normalize_data(self, raw_data: dict, client: BaseApiClient):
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
                "source": client.name(),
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
                "source": client.name()
            }
            rate_data[from_to] = actual_rate
        
        return exchange_rate_data, rate_data
    