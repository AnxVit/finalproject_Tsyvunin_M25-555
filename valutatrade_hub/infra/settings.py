import json
from typing import Any

from valutatrade_hub.core.exceptions import ConfigError


class SettingsLoader:
    """Settings loader class (Singleton)
    Attributes:
    ------------
    __instance: SettingsLoader
    __initialized: is initialized
    _file_path: path to config
    config: config
    """
    __instance = None  # Атрибут класса для хранения единственного экземпляра

    def __new__(cls, *args, **kwargs):
        if cls.__instance is None:
            #print("Создание нового экземпляра SettingsLoader")
            cls.__instance = super().__new__(cls)
        #else:
            #print("Возврат существующего экземпляра SettingsLoader")
        return cls.__instance

    def __init__(self, file_path="config.json"):
        #print(f"Инициализация SettingsLoader с файлом {file_path}")
        if not hasattr(self, '_initialized'):
            self._file_path = file_path
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    self.config = json.load(f)
            except FileNotFoundError:
                raise ConfigError("Конфиг не найден", file_path)
            except Exception as e:
                raise ConfigError(e, file_path)
            self._initialized = True

    def get(self, key: str, default: Any = ...) -> Any:
        """Get value from config"""
        return self.config.get(key, default)
    
    def reload(self):
        """Reload config"""
        with open(self._file_path, "r", encoding="utf-8") as f:
            self.config = json.load(f)

