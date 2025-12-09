import json
from datetime import datetime, timedelta

from valutatrade_hub.core.models import Portfolio, User


class DatabaseManager:
    __instance = None  # Атрибут класса для хранения единственного экземпляра
    def __new__(cls, *args, **kwargs):
        if cls.__instance is None:
            print("Создание нового экземпляра DatabaseManager")
            cls.__instance = super().__new__(cls)
        else:
            print("Возврат существующего экземпляра DatabaseManager")
        return cls.__instance
    
    def __init__(self, path):
        if not hasattr(self, '_initialized'):
            self._path = path
            self._initialized = True
    
    def load(self):
        with open(self._path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data
        
    def save(self, data):
        with open(self._path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

class UserDatabase(DatabaseManager):
    def __init__(self, path):
        if not hasattr(self, '_initialized'):
            super().__init__(path)
            self._cache = None

    def load(self):
        if self._cache is None:
            data = super().load()
            self._cache = data
            return 
        return self._cache

    def save(self, data):
        super().save(data)
        self._cache = None

    def find(self, username):
        data = self.load()
        for user in data:
            if user.get("username", "") == username:
                return User.from_dict(user)

        return None
    
    def get_next_id(self):
        data = self.load()
        if len(data) != 0:
            last_user = data[len(data) - 1]
            id = last_user.get("user_id", 0) + 1
            return id
        return 0
    
    def add(self, user: User):
        data = self.load()
        data.append(user.to_dict())
        self.save(data)

class PortfolioDatabase(DatabaseManager):
    def __init__(self, path):
        if not hasattr(self, '_initialized'):
            super().__init__(path)
            self._cache = None

    def load(self):
        if self._cache is None:
            data = super().load()
            self._cache = data
            return 
        return self._cache

    def save(self, data):
        super().save(data)
        self._cache = None

    def find_by_user(self, user_id):
        data = self.load()
        for portfolio in data:
            if portfolio["user_id"] == user_id:
                return Portfolio.from_dict(portfolio)
        return None
    
    def add(self, portfolio: Portfolio):
        data = self.load()
        data.append(portfolio.to_dict())
        self.save(data)

    def update(self, portfolio_target: Portfolio):
        data = self.load()
        user_id = portfolio_target.user
        for i, portfolio in enumerate(data):
            if portfolio["user_id"] == user_id:
                data[i] = portfolio_target.to_dict()
        self.save(data)

class RateDatabase(DatabaseManager):
    def __init__(self, path):
        if not hasattr(self, '_initialized'):
            super().__init__(path)
            self._cache = None

    def load(self):
        if self._cache is None:
            data = super().load()
            self._cache = data
            return 
        return self._cache

    def save(self, data):
        super().save(data)
        self._cache = None

    def get(self, course, ttl):
        data = self.load()
        info = data.get(course)
        updated_at = info.get("updated_at",
                            datetime.now() - timedelta(seconds=ttl))
        if not info or datetime.now() > updated_at + timedelta(seconds=ttl):
            info = self._update_course(course)
            data[course] = info
            self.save(data)
    
        return info

    def _update_course(self, course):
        pass