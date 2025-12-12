from typing import List, Optional, Tuple

import valutatrade_hub.core.currencies as currencies
import valutatrade_hub.core.models as models
import valutatrade_hub.core.utils as u
import valutatrade_hub.decorators as dec
from valutatrade_hub.infra.database import PortfolioDatabase, RateDatabase, UserDatabase
from valutatrade_hub.infra.settings import SettingsLoader
from valutatrade_hub.parser_service.updater import RatesUpdater


class UseCases:
    """ Business logic class
    Attributes:
    -------------
    settings: settings
    user_repo: users repository
    portfolio_repo: portfolio repository
    rate_repo: rates repository
    updater: rates updater
    base_currency: code of base currency
    _user: login user
    """
    def __init__(self,
                settings: SettingsLoader,
                user_repo: UserDatabase,
                portfolio_repo: PortfolioDatabase,
                rate_repo: RateDatabase,
                updater: RatesUpdater,
                base_currency: str):
        """Initializes the Usecases instance.
        Parameters:
        -----------
        settings: SettingsLoader
            settings
        user_repo: UserDatabase
            users repository
        portfolio_repo: PortfolioDatabase
            portfolio repository
        rate_repo: RateDatabase
            rates repository
        updater: RatesUpdater
            rates updater
        base_currency: str
            code of base currency
        """
    
        if not isinstance(settings, SettingsLoader):
            raise TypeError("Неправильный тип settings")
        self._settings = settings

        if not isinstance(user_repo, UserDatabase):
            raise TypeError("Неправильный тип user repo")
        self._user_repo = user_repo

        if not isinstance(portfolio_repo, PortfolioDatabase):
            raise TypeError("Неправильный тип portfolio repo")
        self._portfolio_repo = portfolio_repo

        if not isinstance(rate_repo, RateDatabase):
            raise TypeError("Неправильный тип rate repo")
        self._rate_repo = rate_repo
        
        if not isinstance(updater, RatesUpdater):
            raise TypeError("Неправильный тип updater")
        self._updater = updater

        if not isinstance(base_currency, str):
            raise TypeError("Неправильный тип base currency")
        currencies.get_currency(base_currency)
        self._base_currency = base_currency

        self._user = None

    def handle_register(self, args):
        """Register user handler
        Parameters:
        -------------
        args: list[str]
            split user's input
        Returns
        ---------
        None
        """
        if not isinstance(args, list):
            raise TypeError("Неправильный тип args")
        for arg in args:
            if not isinstance(arg, str):
                raise TypeError("Неправильный тип arg")
            
        if len(args) != 5:
            raise ValueError("Неправильный ввод")
        
        if args[1] != "--username":
            raise ValueError("Первый аргумент: --username <name>")
        if args[3] != "--password":
            raise ValueError("Второй аргумент: --password <str>")
        username = args[2]
        password = args[4]
        self._register(username, password)    

    def _register(self, username: str, password: str) -> None:
        """Register user
        Parameters:
        -------------
        username: str
            user name
        password: str
            password to register

        Returns
        ---------
        None
        """
        if not isinstance(username, str):
            raise TypeError("Неправильный тип имени")
        if not isinstance(password, str):
            raise TypeError("Неправильный тип пароля")
        
        user = self._user_repo.find(username)
        if user is not None:
            raise ValueError(f"Имя пользователя '{username}' уже занято")
        id = self._user_repo.get_next_id()
        
        new_user = models.User(
            id, 
            username, 
            password=password, 
        )
        
        self._user_repo.add(new_user)
        self._portfolio_repo.add(models.Portfolio(id))

        print(f"Пользователь '{username}' зарегистрирован (id={id})." \
            f"Войдите: login --username {username} --password ****")


    def handle_login(self, args: List[str]) -> None:
        """Login user handler
        Parameters:
        -------------
        args: list[str]
            split user's input
        Returns
        ---------
        None
        """
        if not isinstance(args, list):
            raise TypeError("Неправильный тип args")
        for arg in args:
            if not isinstance(arg, str):
                raise TypeError("Неправильный тип arg")
            
        if len(args) != 5:
            raise ValueError("Неправильный ввод")
        
        if args[1] != "--username":
            raise ValueError("Первый аргумент: --username <name>")
        if args[3] != "--password":
            raise ValueError("Второй аргумент: --password <str>")
        username = args[2]
        password = args[4]
        self._login(username, password)

    def _login(self, username, password):
        """Login user
        Parameters:
        -------------
        username: str
            user name
        password: str
            password to login

        Returns
        ---------
        None
        """
        if not isinstance(username, str):
            raise TypeError("Неправильный тип имени")
        if not isinstance(password, str):
            raise TypeError("Неправильный тип пароля")
            
        user = self._user_repo.find(username)
        if not user:
            raise ValueError(f"Пользователь '{username}' не найден")

        if not user.verify_password(password):
            raise ValueError("Неверный пароль")
        self._user = user
        print(f"Вы вошли как '{username}'")
        

    def handle_show_portfolio(self, args: List[str]) -> None:
        """Show portfolio handler
        Parameters:
        -------------
        args: list[str]
            split user's input
        Returns
        ---------
        None
        """
        if not isinstance(args, list):
            raise TypeError("Неправильный тип args")
        for arg in args:
            if not isinstance(arg, str):
                raise TypeError("Неправильный тип arg")
        base = self._base_currency
        if len(args) == 3:
            if args[1] == "--base":
                base = args[2]
            else:
                raise ValueError(
                    "Первый агрумент: --base <str>"
                )
        elif len(args) != 1:
            raise ValueError(
                "Неправиьный ввод"
            )
        
        if self._user is None:
            raise ValueError("Сначала выполните логин")
            
        self._show_portfolio(base)
        
    def _show_portfolio(self, base: str) -> None:
        """Show user's portfolio
        Parameters:
        -------------
        base: str
            code of target currency

        Returns
        ---------
        None
        """
        if not isinstance(base, str):
            raise TypeError("Неправильный тип базовой валюты")
        
        currencies.get_currency(base)
        portfolio = self._portfolio_repo.find_by_user(self._user.user_id) 
        if not portfolio:
            raise ValueError("Портфель пользователя не найден")
        if not portfolio.is_wallets_exists():
            print("У вас нет кошельков")
            return
        print(f"Портфель пользователя '{self._user.username}' (база: {base}):")
        portfolio.get_total_value(self._get_rate, base)

    def handle_buy(self, args: List[str]) -> None:
        """Buy handler
        Parameters:
        -------------
        args: list[str]
            split user's input
        Returns
        ---------
        None
        """
        if not isinstance(args, list):
            raise TypeError("Неправильный тип args")
        for arg in args:
            if not isinstance(arg, str):
                raise TypeError("Неправильный тип arg")
            
        if len(args) != 5:
            raise ValueError("Неправильная команда")
        
        if args[1] != "--currency":
            raise ValueError("Первый аргумент: --currency <str>")
        
        if args[3] != "--amount":
            raise ValueError("Второй аргумент: --amount <float>")
        
        currency = args[2]
        amount = u.parse_str_to_numeric(args[4])
        
        if self._user is None:
            raise ValueError("Сначала выполните логин")
        
        self._buy(currency, amount)

    @dec.log_action
    def _buy(self, currency: str, amount: float) -> float:
        """Buy amount currency
        Parameters:
        -------------
        currency: str
            code of currency
        amount: float
            amount of currency to buy
        Returns
        ---------
        float
            rate of currency
        """
        if not isinstance(currency, str):
            raise TypeError("Неправильный тип валюты")
        if not isinstance(amount, float):
            raise TypeError("Неправильный тип кол-ва валюты")
        
        if amount <= 0:
            raise ValueError("Кол-во валюты должно быть больше 0")
        currencies.get_currency(currency)
        
        portfolio = self._portfolio_repo.find_by_user(self._user.user_id) 
        if not portfolio:
            raise ValueError("Портфель пользователя не найден")
        
        rate, _ = self._get_rate(currency, self._base_currency)
        if rate is None:
            return
        
        wallet = portfolio.get_wallet(currency)
        if not wallet:
            portfolio.add_currency(currency)
            wallet = portfolio.get_wallet(currency)

        balance = wallet.balance
        wallet.deposit(amount)

        self._portfolio_repo.update(portfolio)

        print(f"Покупка выполнена: {amount} {currency} "\
              f"по курсу {rate} {self._base_currency}/{currency}")
        print("Изменения в портфеле: ")
        print(f'{currency}: было {balance} -> стало {balance + amount}')
        print(f"Оценочная стоимость покупки: {amount * rate} {self._base_currency}")
        return rate

    def handle_sell(self, args: List[str]) -> None:
        """Sell handler
        Parameters:
        -------------
        args: list[str]
            split user's input
        Returns
        ---------
        None
        """
        if not isinstance(args, list):
            raise TypeError("Неправильный тип args")
        for arg in args:
            if not isinstance(arg, str):
                raise TypeError("Неправильный тип arg")
            
        if len(args) != 5:
            raise ValueError("Неправильная команда")
        
        if args[1] != "--currency":
            raise ValueError("Первый аргумент: --currency <str>")
        
        if args[3] != "--amount":
            raise ValueError("Второй аргумент: --amount <float>")
        
        currency = args[2]
        amount = u.parse_str_to_numeric(args[4])
        
        if self._user is None:
            raise ValueError("Сначала выполните логин")
        
        self._sell(currency, amount)

    @dec.log_action
    def _sell(self, currency: str, amount: float) -> float:
        """Sell amount currency
        Parameters:
        -------------
        currency: str
            code of currency
        amount: float
            amount of currency to sell
        Returns
        ---------
        float
            rate of currency
        """
        if not isinstance(currency, str):
            raise TypeError("Неправильный тип валюты")
        if not isinstance(amount, float):
            raise TypeError("Неправильный тип кол-ва валюты")
        
        if amount <= 0:
            raise ValueError("Кол-во валюты должно быть больше 0")
        currencies.get_currency(currency)

        portfolio = self._portfolio_repo.find_by_user(self._user.user_id)
        if not portfolio:
            raise ValueError("Портфель пользователя не найден")
        
        rate, _ = self._get_rate(currency, self._base_currency)
        if rate is None:
            return
        
        wallet = portfolio.get_wallet(currency)
        if not wallet:
            print(f"У вас нет кошелька {currency}. " \
                "Добавьте валюту: она создаётся автоматически при первой покупке."
            )
            return ValueError("Отсутсвие кошельков")

        balance = wallet.balance
        wallet.withdraw(amount)

        self._portfolio_repo.update(portfolio)

        print(f'Продажа выполнена: {amount} {currency} по курсу' \
              f' {rate} {self._base_currency}/{currency}')
        print("Изменения в портфеле:")
        was = balance
        become = balance - amount
        print(f"- {currency}: было {was} → стало {become}")
        print(f"Оценочная выручка: {amount * rate} {self._base_currency}")
        return rate
    
    def handle_get_rate(self, args: List[str]) -> None:
        """Get rate handler
        Checking user's input 
        Parameters:
        -------------
        args: list[str]
            split user's input
        Returns
        ---------
        None
        """
        if not isinstance(args, list):
            raise TypeError("Неправильный тип args")
        for arg in args:
            if not isinstance(arg, str):
                raise TypeError("Неправильный тип arg")
            
        if len(args) != 5:
            raise ValueError("Неправильная команда")
        
        if args[1] != "--from":
            raise ValueError("Первый аргумент: --from <str>")
        
        if args[3] != "--to":
            raise ValueError("Второй аргумент: --to <str>")
        
        fromArg = args[2]
        toArg = args[4]
        rate, _ = self._get_rate(fromArg, toArg)
        if rate is None:
            return
        print(f'Курс {fromArg} -> {toArg}: {rate}' \
                f'(обновлено: {rate})')

    def _get_rate(self, fromArg: str, toArg: str) -> Tuple[float, str]:
        """Get rate
        Checking currency
        If expired - update
        Parameters:
        -------------
        fromArg: str
            source currency
        toArg: str
            target currency
        Returns
        ---------
        (float, str)
            rate, updated at
        """
        if not isinstance(fromArg, str):
            raise TypeError("Неправильный тип исходной валюты")
        if not isinstance(toArg, str):
            raise TypeError("Неправильный тип целевой валюты")
        currencies.get_currency(fromArg)
        currencies.get_currency(toArg)

        course = fromArg + "_" + toArg
        ttl = self._settings.get("rate_ttl")
        
        info = self._rate_repo.get(course, ttl)
        if info is None:
            print("Необходимо получить данные")
            self._updater.run_update()
            info = self._rate_repo.get(course, ttl)
            if info is None:
                print("Такого курса сейчас нет")
                return

        return info["rate"], info["updated_at"]

    def handle_update_rates(self, args: List[str]) -> None:
        """Update rates handler
        Checking user's input 
        Update rates
        Parameters:
        -------------
        args: list[str]
            split user's input
        Returns
        ---------
        None
        """
        if not isinstance(args, list):
            raise TypeError("Неправильный тип args")
        for arg in args:
            if not isinstance(arg, str):
                raise TypeError("Неправильный тип arg")
            
        if len(args) == 1:
            self._updater.run_update()
            return

        if len(args) == 3:
            if args[1] != "--source":
                raise ValueError("Первый аргумент: --source <str>")
            
            self._updater.run_update_by_source(args[2])
            return
        
        raise ValueError("Неправильный ввод")

    def handle_show_rates(self, args: List[str]) -> None:
        """ Show rates handler
        Checking user's input 
        Parameters:
        -------------
        args: list[str]
            split user's input
        Returns
        ---------
        None
        """
        if not isinstance(args, list):
            raise TypeError("Неправильный тип args")
        for arg in args:
            if not isinstance(arg, str):
                raise TypeError("Неправильный тип arg")
            
        if len(args) != 3:
            raise ValueError("Неправильная команда")
        
        currency = None
        top = None
        for i in range(1, len(args), 2):
            match args[i]:
                case "--currency":
                    currency = args[i+1]
                case "--top":
                    top = u.parse_str_to_int(args[i+1])
                case _:
                    raise ValueError("Неправильная команда")
    
        if currency and top:
            raise ValueError("Должен быть один параметр: --currency или --top")
        
        self._show_rates(currency, top)

    def _show_rates(self, currency: Optional[str], top: Optional[int]) -> None:
        """Show a list of current courses from 
        the local cache with the ability to filter.
        Parameters
        ----------
        currency: Optional[str]
            code of currency
        top: Optional[int]
            N most expensive cryptocurrencies
        Returns
        -------
        None
        """
        from_to = None
        if currency is not None:
            currencies.get_currency(currency)
            from_to = currency + "_" + self._base_currency
        info, last_refresh = self._rate_repo.show_rates(from_to, top)
        print(f"Rates from cache (updated at {last_refresh}):")
        for course in info:
            rate = course[1]["rate"]
            print(f"- {course[0]}: {rate}")
