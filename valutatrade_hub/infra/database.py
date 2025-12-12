import json
from datetime import datetime, timedelta
from typing import List, Optional, Tuple

from valutatrade_hub.core.models import Portfolio, User


class DatabaseManager:
    """Database manager (Singleton)
    Attributes:
    __instance: DatabaseManager
    __initialized: is initialized
    _path: path to data file
    """
    __instance = None  # Атрибут класса для хранения единственного экземпляра
    def __new__(cls, *args, **kwargs):
        if cls.__instance is None:
            #print("Создание нового экземпляра DatabaseManager")
            cls.__instance = super().__new__(cls)
        #else:
            #print("Возврат существующего экземпляра DatabaseManager")
        return cls.__instance
    
    def __init__(self, path: str):
        if not hasattr(self, '_initialized'):
            self._path = path
            self._initialized = True
    
    def load(self):
        """Load data from file
        Parameters:
        -----------
        None

        Returns:
        --------
        dict:
            json data
        """
        with open(self._path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data
        
    def save(self, data: dict):
        """Save data from file
        Parameters:
        -----------
        data: dict
            json data

        Returns:
        --------
        None
        """
        if not isinstance(data, (dict, list)):
            raise TypeError("Неправильный тип сохранения данных")
        with open(self._path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

class UserDatabase(DatabaseManager):
    """User database
    Attributes:
    __instance: UserDatabase
    __initialized: is initialized
    _cache: cache of data
    """
    def __init__(self, path):
        if not hasattr(self, '_initialized'):
            super().__init__(path)
            self._cache = None

    def load(self) -> dict:
        """Load users from file (or cache)
        Parameters:
        -----------
        None

        Returns:
        --------
        dict:
            json data
        """
        if self._cache is None:
            data = super().load()
            self._cache = data
        return self._cache

    def save(self, data: dict):
        """Save users to file
        Parameters:
        -----------
        data: dict
            json data

        Returns:
        --------
        None
        """
        if not isinstance(data, list):
            raise TypeError("Неправильный тип сохранения данных")
        super().save(data)
        self._cache = None

    def find(self, username: str):
        """Find user by username
        Parameters:
        -----------
        username: str
            user name
        
        Returns:
        --------
        User | None
            user
        """
        if not isinstance(username, str):
            raise TypeError("Неправильный тип имени пользователя")
        data = self.load()
        for user in data:
            if user.get("username", "") == username:
                return User.from_dict(user)

        return None
    
    def get_next_id(self) -> int:
        """Get ID for new user"""
        data = self.load()
        if len(data) != 0:
            last_user = data[len(data) - 1]
            id = last_user.get("user_id", 0) + 1
            return id
        return 0
    
    def add(self, user: User):
        """Add user to database
        Parameters:
        -----------
        user: User
            user
        Returns:
        --------
        None
        """
        if not isinstance(user, User):
            raise TypeError("Непраильный тип пользователя")
        
        data = self.load()
        data.append(user.to_dict())
        self.save(data)

class PortfolioDatabase(DatabaseManager):
    """Portfolio database
    Attributes:
    __instance: PortfolioDatabase
    __initialized: is initialized
    _cache: cache of data
    """
    def __init__(self, path):
        if not hasattr(self, '_initialized'):
            super().__init__(path)
            self._cache = None

    def load(self) -> dict:
        """Load portfolios from file (or cache)
        Parameters:
        -----------
        None

        Returns:
        --------
        dict:
            json data
        """
        if self._cache is None:
            data = super().load()
            self._cache = data
        return self._cache

    def save(self, data):
        """Save portfoilios to file
        Parameters:
        -----------
        data: dict
            json data

        Returns:
        --------
        None
        """
        if not isinstance(data, list):
            raise TypeError("Неправильный тип сохранения данных")
        super().save(data)
        self._cache = None

    def find_by_user(self, user_id: int) -> Portfolio:
        """Find portfolio by user ID
        Parameters:
        -----------
        user_id: int
            user ID
        
        Returns:
        --------
        Portfolio
            portfolio of user with ID: user_id
        """
        if not isinstance(user_id, int):
            raise TypeError("Неправильный тип id пользователя")
        data = self.load()
        for portfolio in data:
            if portfolio["user_id"] == user_id:
                return Portfolio.from_dict(portfolio)
        return None
    
    def add(self, portfolio: Portfolio):
        """Add new portfolio to database"""
        if not isinstance(portfolio, Portfolio):
            raise TypeError("Неправильный тип портфолио")
        data = self.load()
        data.append(portfolio.to_dict())
        self.save(data)

    def update(self, portfolio_target: Portfolio):
        """Update portfolio to database"""
        if not isinstance(portfolio_target, Portfolio):
            raise TypeError("Неправильный тип портфолио")
        data = self.load()
        user_id = portfolio_target.user
        for i, portfolio in enumerate(data):
            if portfolio["user_id"] == user_id:
                data[i] = portfolio_target.to_dict()
        self.save(data)

class RateDatabase(DatabaseManager):
    """Rates database
    Attributes:
    __instance: RateDatabase
    __initialized: is initialized
    _cache: cache of data
    """
    def __init__(self, path):
        if not hasattr(self, '_initialized'):
            super().__init__(path)
            self._cache = None

    def load(self):
        """Load rates from file (or cache)
        Parameters:
        -----------
        None

        Returns:
        --------
        dict:
            json data
        """
        if self._cache is None:
            data = super().load()
            self._cache = data
        return self._cache

    def get(self, course: str, ttl: int) -> Optional[dict]:
        """Get info about course
        Parameters:
        -----------
        course: str
            {target currency}_{source currency}
        ttl: int
            time to live of data

        Returns:
        --------
        dict | None
            info about course
        """
        if not isinstance(course, str):
            raise TypeError("Неправильный тип курса")
        if not isinstance(ttl, int):
            raise TypeError("Неправильный тип TTL")
        
        if ttl <= 0:
            raise ValueError("TTL должен быть больше нуля")
        
        data = self._data()
        pairs = data.get("pairs")
        if not pairs:
            return
        info = pairs.get(course)
        if info is None:
            return
        updated_at_str = info.get("updated_at",
                            datetime.now() - timedelta(seconds=ttl))
        updated_at = datetime.fromisoformat(updated_at_str)
        if datetime.now() > updated_at + timedelta(seconds=ttl):
            self._cache = None
            return
    
        return info
    
    def show_rates(self, 
                   course: Optional[str], 
                   top: Optional[int]) -> List[Tuple[str, dict]]:
        """Show rates by filter: course or top
        - course: show rates for course
        - top: show N rates by desc
        Parameters:
        -----------
        course: str
            {target currency}_{source currency}
        top: int
            amount of currency

        Returns:
        --------
        List[Tuple[[str, dict]]] | None
            info about rates
        """
    
        data = self._data()
        pairs = data.get("pairs")
        if not pairs:
            return
        last_refresh = data.get("last_refresh")
        
        if course is not None:
            if not isinstance(course, str):
                raise TypeError("Неправильный тип курса")
            info = pairs.get(course)
            return [(course, info)], last_refresh
    
        if top is not None:
            if not isinstance(top, int):
                raise TypeError("Неправильный тип кол-ва курсов")
            if top <= 0:
                raise ValueError("Кол-во курсов должно быть больше нуля")
            
            sorted_rates = sorted(
                pairs.items(), 
                key=lambda x: x[1].get('rate'), 
                reverse=True
            )
            return sorted_rates[:top], last_refresh
    
        return list(pairs), last_refresh
    
    def _data(self):
        """Get data from cache with check"""
        data = self.load()
        pairs = data.get("pairs")
        if not pairs:
            self._cache = None
            data = self.load()
        return data