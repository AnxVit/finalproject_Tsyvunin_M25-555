import json


class ExchangeRateDatabase:
    """ExchangeRate Database (Singleton)
    Attributes:
    __instance: DatabaseManager
    __initialized: is initialized
    _path_exchange: path of exchange rates file
    _path_actual: path rates file
    _start: start collect rates
    _data: data rates
    _temp_data: temporary data storage
    """
    __instance = None  # Атрибут класса для хранения единственного экземпляра
    def __new__(cls, *args, **kwargs):
        if cls.__instance is None:
            #print("Создание нового экземпляра ExchangeRateDatabase")
            cls.__instance = super().__new__(cls)
        #else:
            #print("Возврат существующего экземпляра ExchangeRateDatabase")
        return cls.__instance
    
    def __init__(self, path_exchange, path_actual):
        if not hasattr(self, '_initialized'):
            self._path_exchange = path_exchange
            self._path_actual = path_actual
            self._initialized = True

    def _load_exchange(self):
        """Load data from exhange rates file
        Parameters:
        -----------
        None

        Returns:
        --------
        dict:
            json data
        """
        with open(self._path_exchange, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data
        
    def _save_exchange(self, data):
        """Save exchange rates data to file
        Parameters:
        -----------
        data: dict
            json data

        Returns:
        --------
        None
        """
        if not isinstance(data, dict):
            raise TypeError("Неправильный тип сохранения данных")
        
        with open(self._path_exchange, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

    def _load_actual(self):
        """Load data from actual rates file
        Parameters:
        -----------
        None

        Returns:
        --------
        dict:
            json data
        """
        with open(self._path_actual, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data

    def _save_actual(self, data):
        """Save actual rates data to file
        Parameters:
        -----------
        data: dict
            json data

        Returns:
        --------
        None
        """
        if not isinstance(data, dict):
            raise TypeError("Неправильный тип сохранения данных")
        
        with open(self._path_actual, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

    def start_update_rate(self, start_update: str):
        """Start collect rates data"""
        if not isinstance(start_update, str):
            raise TypeError("Неправильный тип времени")
        self._start = True
        data_pairs = self._load_actual().get("pairs")
        if not data_pairs:
            data_pairs = {}
        self._data = {"pairs": data_pairs, "last_refresh": start_update}
        self._temp_data = {}

    def update_rate(self, actual_rate: dict):
        """Collect actual rates"""
        if not isinstance(actual_rate, dict):
            raise TypeError("Неправильный тип данных")
        if not self._start:
            raise Exception("Начните обновление курсов")
        
        for from_to, info in actual_rate.items():
            self._temp_data[from_to] = info

    def finish_update(self):
        """Save collected data to file"""
        for from_to, info in self._temp_data.items():
            self._data["pairs"][from_to] = info
        
        self._start = False
        self._save_actual(self._data)

    def add_exchange(self, exchange_rate: dict):
        """Add exchange data to file
        Parameters:
        -----------
        exchange_rate: dict
            exchange data

        Returns:
        -------
        None
        """
        if not isinstance(exchange_rate, dict):
            raise TypeError("Неправильный тип данных")
        data = self._load_exchange()
        for from_to, info in exchange_rate.items():
            list_rates = data.get(from_to)
            if list_rates is None:
                data[from_to] = [info]
            else:
                data[from_to].append(info)
        self._save_exchange(data)
        
