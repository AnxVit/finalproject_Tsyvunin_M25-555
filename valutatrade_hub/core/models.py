import copy
import hashlib
import os
import secrets
from datetime import datetime
from typing import Callable, Dict, Optional, Tuple

from valutatrade_hub.core.exceptions import InsufficientFundsError


class User:
    """User class
    Attributes:
    ------------
    _user_id: user ID
    _username: user name
    _hashed_password: hashed password
    _salt: password salt
    _registration_date: registration date
    """
    def __init__(self, 
                user_id: int, 
                username: str,
                password: Optional[str] = None,
                hashed_password: Optional[str] = None, 
                salt: Optional[str] = None, 
                registration_date: Optional[datetime] = None):
        """Initializes the user object.
        Parameters:
        -----------
        user_id: int
            user ID
        username: str
            user name
        password: Optional[str]
            user's password
        hashed_password: Optional[str]
            hashed password
        registration_date: Optional[datetime]
            registration date
        """
        if not isinstance(user_id, int) and user_id < 0:
            raise ValueError("ID не может быть меньше нуля")
        self._user_id = user_id
        
        if not username or username.strip() == "":
            raise ValueError("Имя не может быть пустым")
        self._username = username

        if salt is None:
            self._salt = os.urandom(8).hex()
        else:
            self._salt = salt

        if password is not None:
            self._validate_password(password)
            self._hashed_password = self._hash_password(password)
        elif hashed_password is not None:
            self._hashed_password = hashed_password
        else:
            raise ValueError("необходимо указать пароль")
        
        if registration_date is None:
            self._registration_date = datetime.now()
        elif isinstance(registration_date, datetime):
            self._registration_date = registration_date
        else:
            raise TypeError("неправильный формат времени регитсрации")

    @property
    def user_id(self) -> int:
        """User ID getter"""
        return self._user_id
    
    @property
    def username(self) -> str:
        """User name getter"""
        return self._username
    
    @username.setter
    def username(self, new_username: str):
        """User name setter"""
        if not isinstance(new_username, str):
            raise ValueError("Неправильный тип имени")
        
        if new_username == "":
            raise ValueError("Имя не может быть пустым")

        self._username = new_username

    @property
    def hashed_password(self) -> str:
        """Hashed password getter"""
        return self._hashed_password
    
    @hashed_password.setter
    def hashed_password(self, new_password: str):
        """Hashed password setter"""
        self._validate_password(new_password)
        self._hashed_password = self._hash_password(new_password)

    @property
    def salt(self) -> str:
        """Salt getter"""
        return self._salt
    
    @property
    def registration_date(self) -> datetime:
        """Registration date getter"""
        return self._registration_date
    
    @registration_date.setter
    def registration_date(self, date: datetime):
        """Registration date setter"""
        if not isinstance(date, datetime):
            raise ValueError("Неверный тип даты регитсрации")
        self.registration_date = date

    def _hash_password(self, password: str) -> str:
        """Hash password
        Parameters:
        -----------
        password: str
            user password
        Returns:
        -------
        str:
            hashed password
        """
        if not isinstance(password, str):
            raise TypeError("Неправильный тип пароля")
        
        self._validate_password(password)
        data = (password + self.salt).encode('utf-8')
        return hashlib.sha256(data).hexdigest()
    
    @staticmethod
    def _validate_password(password: str):
        """Checking password"""
        if not isinstance(password, str):
            raise TypeError("Неправильный тип пароля")
        
        if len(password) < 4:
                raise ValueError("Пароль должен состоять минимум из 4 символов")

    def get_user_info(self):
        """Print user's info"""
        print("user_id: ", self.user_id)
        print("username: ", self.username)
        print("registration date: ", self.registration_date)

    def change_password(self, new_password: str):
        """Change user's password"""
        if not isinstance(new_password, str):
            raise TypeError("Неправильный тип пароля")
        
        self._validate_password(new_password)
        self._hashed_password = self._hash_password(new_password)

    def verify_password(self, password: str) -> bool:
        """Verify password
        Parameters:
        -----------
        password: str
            user's password
        Returns:
        bool
            is user's password
        """
        if not isinstance(password, str):
            raise TypeError("Неправильный тип пароля")
        
        return secrets.compare_digest(
            self._hash_password(password), 
            self.hashed_password
        )
    
    def to_dict(self) -> dict:
        """User object to dict"""
        return {
            "user_id": self.user_id,
            "username": self.username,
            "hashed_password": self.hashed_password,
            "salt": self.salt,
            "registration_date": self.registration_date.isoformat()
        }
    
    @staticmethod
    def from_dict(d: dict):
        """From dict to user object"""
        if not isinstance(d, dict):
            raise TypeError("Неправильный тип")
        return User(
            user_id=d.get("user_id"),
            username=d.get("username"),
            hashed_password=d.get("hashed_password"),
            salt=d.get("salt"),
            registration_date=datetime.fromisoformat(d.get("registration_date"))
        )

class Wallet:
    """Wallet class
    Attributes:
    ------------
    currency_code: code of currency
    _balance: wallet balance
    """
    def __init__(self, currency_code: str, balance: Optional[float] = 0.0):
        """Initializes the user object.
        Parameters:
        -----------
        currency_code: str
            code of currency
        balance: Optional[float]
            first balance
        """
        if not isinstance(balance, float):
            raise TypeError("Неправильный тип пополнения")
        
        if balance < 0:
            raise ValueError("Баланс должен быть больше нуля")
        
        self.currency_code = currency_code
        self._balance = balance

    def deposit(self, amount: float):
        """Deposit money to balance"""
        if not isinstance(amount, (float, int)):
            raise TypeError("Неправильный тип пополнения")
        
        if amount <= 0:
            raise ValueError("Пополение должно быть положительным числом")
        
        self._balance += amount

    def withdraw(self, amount: float):
        """Withdraw money from balance"""
        if not isinstance(amount, (float, int)):
            raise TypeError("Неправильный тип пополнения")
        
        if amount <= 0:
            raise ValueError("Снятие должно быть положительным числом")
        
        if self._balance - amount < 0:
            raise InsufficientFundsError(
                self._balance,
                amount,
                self.currency_code
            )
        
        self._balance -= amount

    def get_balance_info(self):
        "Print balance info"
        print(
            f"balance: {self._balance} \n" \
            f"currency_code: {self.currency_code}"
        )

    @property
    def balance(self) -> float:
        """Balance getter"""
        return self._balance
    
    @balance.setter
    def balance(self, new_balance: float):
        """Balance setter"""
        if not isinstance(new_balance, float):
            raise TypeError("Неправильный тип баланса")
        
        if new_balance < 0.0:
            raise ValueError("Баланс не может быть отрицательный")
        
        self._balance = new_balance

    def to_dict(self):
        """Wallet object to dict """
        return {
            "currency_code": self.currency_code,
            "balance": self._balance
        }

class Portfolio:
    """Portfolio class
    Attributes:
    ------------
    _user_id: user ID
    _wallets: wallets user
    """
    def __init__(self, user_id: int, wallets: Optional[Dict[str, Wallet]] = dict()):
        """Initializes the portfolio object.
        Parameters:
        -----------
        user_id: int
            user ID
        wallets: Optional[Dict[str, Wallet]]
            user's wallets
        """
        if isinstance(wallets, dict):
            is_all_strings = all(
                isinstance(k, str) and isinstance(v, Wallet) 
                for k, v in wallets.items()
            )
            if not is_all_strings:
                raise TypeError("Неверный тип кошелька")
        else:
            raise TypeError("Неверный тип кошельков")
        
        if not isinstance(user_id, int) and user_id < 0:
            raise ValueError("ID не может быть меньше нуля")
        
        self._user_id = user_id
        self._wallets = wallets

    def add_currency(self, currency_code: str):
        """Add wallet by currency code
        Parameters:
        -----------
        currency_code: str
            wallet code of currency 
        
        Returns:
        -------
        None
        """
        if not isinstance(currency_code, str):
            raise TypeError("Неправильный тип кода валюты")
        
        if currency_code in self._wallets:
            raise ValueError("Такой кошелек уже есть")
        
        self._wallets[currency_code] = Wallet(currency_code)

    def get_total_value(
            self, 
            get_rate: Callable[[str, str], Tuple[float, str]],
            base_currency: str ='USD',
        ):
        """Print all users wallets
        Parameters:
        -----------
        get_rate: Callable[[str, str], Tuple[float, str]]
            get rate of currency and last update
        base_currency: str
            code of base currency
        Returns:
        --------
        None
        """
        if not isinstance(base_currency, str):
            raise TypeError("Неправильный тип кода валюты")
        wallet_sum = 0 
        for currency, value in self._wallets.items():
            amount = value.balance
            rate, _ = get_rate(currency, base_currency)
            print(f"- {currency}: {amount} -> {rate * amount} {base_currency}")
            wallet_sum += rate * amount
        print("---------------------------------")
        print(f"Итог: {wallet_sum} {base_currency}")
        
    def get_wallet(self, currency_code: str) -> Wallet:
        """ Get wallet by currency code
        Parameters:
        -----------
        currency_code: str
            code of currency
        Returns:
        --------
        Wallet
            wallet with currency_code
        """
        if not isinstance(currency_code, str):
            raise TypeError("Неправильный тип кода валюты")
        
        return self._wallets.get(currency_code, None)
    
    def is_wallets_exists(self) -> bool:
        """Checking there is at least one wallet"""
        return len(self._wallets) > 0

    @property
    def user(self) -> int:
        """User ID getter"""
        return self._user_id

    @property
    def all_wallets(self) -> Dict[str, Wallet]:
        """Wallets getter"""
        return copy.deepcopy(self._wallets)
    
    def to_dict(self) -> dict:
        """Portfolio object to dict """
        wallets = {}
        for currency, wallet in self._wallets.items():
            wallets[currency] = wallet.to_dict()

        return {
            "user_id": self._user_id,
            "wallets": wallets
        }
    
    @staticmethod
    def from_dict(d: Dict):
        """From dict to portfolio object"""
        if not isinstance(d, dict):
            raise TypeError("Неправильный тип")
        
        wallets = {}
        for currency, balance in d["wallets"].items():
            wallets[currency] = Wallet(currency, balance["balance"])
        return Portfolio(
            d["user_id"],
            wallets
        )