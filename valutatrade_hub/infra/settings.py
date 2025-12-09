import json
from typing import Any

from valutatrade_hub.core.exceptions import LogReadingError


class SettingsLoader:
    __instance = None  # Атрибут класса для хранения единственного экземпляра

    def __new__(cls, *args, **kwargs):
        if cls.__instance is None:
            print("Создание нового экземпляра SettingsLoader")
            cls.__instance = super().__new__(cls)
        else:
            print("Возврат существующего экземпляра SettingsLoader")
        return cls.__instance

    def __init__(self, file_path="config.json"):
        print(f"Инициализация SettingsLoader с файлом {file_path}")
        if not hasattr(self, '_initialized'):
            self._file_path = file_path
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    self.config = json.load(f)
            except FileNotFoundError:
                raise LogReadingError("Лог-файл не найден")
            except Exception as e:
                raise LogReadingError(e)
            self._initialized = True

    def get(self, key: str, default: Any = ...) -> Any:
        return self.config.get(key, default)
    
    def reload(self):
        with open(self._file_path, "r", encoding="utf-8") as f:
            self.config = json.load(f)

