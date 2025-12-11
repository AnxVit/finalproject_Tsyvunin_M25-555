import json


class ExchageRateDatabase:
    __instance = None  # Атрибут класса для хранения единственного экземпляра
    def __new__(cls, *args, **kwargs):
        if cls.__instance is None:
            print("Создание нового экземпляра ExchageRateDatabase")
            cls.__instance = super().__new__(cls)
        else:
            print("Возврат существующего экземпляра ExchageRateDatabase")
        return cls.__instance
    
    def __init__(self, path_exchange, path_actual):
        if not hasattr(self, '_initialized'):
            self._path_exchange = path_exchange
            self._path_actual = path_actual
            self._initialized = True

    def _load_exchange(self):
        with open(self._path_exchange, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data
        
    def _save_exchange(self, data):
        with open(self._path_exchange, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

    def _load_actual(self):
         with open(self._path_actual, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data

    def _save_actual(self, data):
        with open(self._path_actual, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

    def start_update_rate(self, start_update):
        self._start = True
        data_pairs = self._load_actual().get("pairs")
        self._data = {"pairs": data_pairs, "last_refresh": start_update}
        self._temp_data = {}

    def update_rate(self, actual_rate: dict):
        if not self._start:
            raise Exception("Начните обновление курсов")
        
        for from_to, info in actual_rate.items():
            self._temp_data[from_to] = info

    def finish_update(self):     
        for from_to, info in self._temp_data.items():
            self._data["pairs"][from_to] = info
        
        self._start = False
        self._save_actual(self._data)

    def add_exchange(self, exchange_rate):
        data = self._load_exchange()
        for from_to, info in exchange_rate.items():
            list_rates = data.get(from_to)
            if list_rates is None:
                data[from_to] = list(info)
            else:
                data[from_to].append(info)
        self._save_exchange(data)
        
