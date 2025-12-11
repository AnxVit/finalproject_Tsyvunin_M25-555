import copy
import hashlib
import os
import secrets
from datetime import datetime
from typing import Dict, Optional

from valutatrade_hub.core.exceptions import InsufficientFundsError


class User:
    def __init__(self, 
                user_id, 
                username: str,
                password: Optional[str] = None,
                hashed_password: Optional[str] = None, 
                salt: Optional[str] = None, 
                registration_date: Optional[datetime] = None):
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
    def user_id(self):
        return self._user_id
    
    @property
    def username(self):
        return self._username
    
    @username.setter
    def username(self, new_username: str):
        if not isinstance(new_username, str):
            raise ValueError("Неправильный тип имени")
        
        if new_username == "":
            raise ValueError("Имя не может быть пустым")

        self._username = new_username

    @property
    def hashed_password(self):
        return self._hashed_password
    
    @hashed_password.setter
    def hashed_password(self, new_password: str):
        self._validate_password(new_password)
        self._hashed_password = self._hash_password(new_password)

    @property
    def salt(self):
        return self._salt
    
    @property
    def registration_date(self):
        return self._registration_date
    
    @registration_date.setter
    def registration_date(self, date: datetime):
        if not isinstance(date, datetime):
            raise ValueError("Неверный тип даты регитсрации")
        self.registration_date = date

    def _hash_password(self, password):
        data = (password + self._salt).encode('utf-8')
        return hashlib.sha256(data).hexdigest()
    
    @staticmethod
    def _validate_password(password):
        if len(password) < 4:
                raise ValueError("Пароль должен состоять минимум из 4 символов")

    def get_user_info(self):
        print("user_id: ", self._user_id)
        print("username: ", self._username)
        print("registration date: ", self._registration_date)

    def change_password(self, new_password: str):
        self._validate_password(new_password)
        self._hashed_password = self._hash_password(new_password)

    def verify_password(self, password: str):
        return secrets.compare_digest(
            self._hash_password(password), 
            self._hashed_password
        )
    
    def to_dict(self):
        return {
            "user_id": self._user_id,
            "username": self._username,
            "hashed_password": self._hashed_password,
            "salt": self._salt,
            "registration_date": self._registration_date.isoformat()
        }
    
    @staticmethod
    def from_dict(d):
        return User(
            user_id=d["user_id"],
            username=d["username"],
            hashed_password=d["hashed_password"],
            salt=d["salt"],
            registration_date=datetime.fromisoformat(d["registration_date"])
        )

class Wallet:
    def __init__(self, currency_code: str, balance: float = 0.0):
        if not isinstance(balance, (float, int)):
            raise TypeError("Неправильный тип пополнения")
        
        if balance < 0:
            raise ValueError("Баланс должен быть больше нуля")
        
        self.currency_code = currency_code
        self._balance = balance

    def deposit(self, amount: float):
        if not isinstance(amount, (float, int)):
            raise TypeError("Неправильный тип пополнения")
        
        if amount <= 0:
            raise ValueError("Пополение должно быть положительным числом")
        
        self._balance += amount

    def withdraw(self, amount: float):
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
        return {
            "balance": self._balance,
            "currency_code": self.currency_code
        }

    @property
    def balance(self):
        return self._balance
    
    @balance.setter
    def balance(self, new_balance: float):
        if not isinstance(new_balance, (float, int)):
            raise TypeError("Неправильный тип баланса")
        
        if new_balance < 0.0:
            raise ValueError("Баланс не может быть отрицательный")
        
        self._balance = new_balance

    def to_dict(self):
        return {
            "currency_code": self.currency_code,
            "balance": self._balance
        }

class Portfolio:
    def __init__(self, user_id: int, wallets: Dict[str, Wallet] = dict()):
        if isinstance(wallets, dict):
            is_all_strings = all(
                isinstance(k, str) and isinstance(v, Wallet) 
                for k, v in wallets.items()
            )
            if not is_all_strings:
                raise TypeError("неверный тип кошельков")
        else:
            raise TypeError("неверный тип кошельков")
        
        if not isinstance(user_id, int) and user_id < 0:
            raise ValueError("ID не может быть меньше нуля")
        
        self._user_id = user_id
        self._wallets = wallets

    def add_currency(self, currency_code: str):
        if currency_code in self._wallets:
            raise ValueError("Такой кошелек уже есть")
        
        
        self._wallets[currency_code] = Wallet(currency_code)


    def get_total_value(
            self, 
            get_rate,
            base_currency: str ='USD',
        ):
        wallet_sum = 0 
        for currency, value in self._wallets.items():
            amount = value.balance
            rate = get_rate(currency, base_currency, False)
            print(f"- {currency}: {amount} -> {rate * amount} {base_currency}")
            wallet_sum += rate * amount
        print("---------------------------------")
        print(f"Итог: {wallet_sum} {base_currency}")
        

    def get_wallet(self, currency_code: str):
        return self._wallets.get(currency_code, None)
    
    def is_wallets_exists(self):
        return len(self._wallets) > 0

    @property
    def user(self):
        return self._user_id

    @property
    def all_wallets(self):
        return copy.deepcopy(self._wallets)
    
    def to_dict(self):
        wallets = {}
        for currency, wallet in self._wallets.items():
            wallets[currency] = wallet.to_dict()

        return {
            "user_id": self._user_id,
            "wallets": wallets
        }
    
    @staticmethod
    def from_dict(d: Dict):
        wallets = {}
        for currency, balance in d["wallets"].items():
            wallets[currency] = Wallet(currency, balance["balance"])
        return Portfolio(
            d["user_id"],
            wallets
        )