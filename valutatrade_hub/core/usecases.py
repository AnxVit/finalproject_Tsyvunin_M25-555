
import valutatrade_hub.core.currencies as currencies
import valutatrade_hub.core.models as models
import valutatrade_hub.core.utils as u
import valutatrade_hub.decorators as dec
from valutatrade_hub.infra.database import PortfolioDatabase, RateDatabase, UserDatabase
from valutatrade_hub.infra.settings import SettingsLoader
from valutatrade_hub.parser_service.updater import RatesUpdater


class UseCases:
    def __init__(self,
                settings: SettingsLoader,
                user_repo: UserDatabase,
                portfolio_repo: PortfolioDatabase,
                rate_repo: RateDatabase,
                updater: RatesUpdater,
                base_currency: str):
        self._settings = settings
        self._user_repo = user_repo
        self._portfolio_repo = portfolio_repo
        self._rate_repo = rate_repo
        self._updater = updater
        self._user = None
        self._base_currency = base_currency

    def handle_register(self, args):
        if len(args) != 5:
            raise ValueError("Неправильный ввод")
        
        if args[1] != "--username":
            raise ValueError("Первый аргумент: --username <name>")
        if args[3] != "--password":
            raise ValueError("Второй аргумент: --password <str>")
        username = args[2]
        password = args[4]
        self._register(username, password)    

    def _register(self, username: str, password: str):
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


    def handle_login(self, args):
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
        user = self._user_repo.find(username)
        if not user:
            raise ValueError(f"Пользователь '{username}' не найден")

        if not user.verify_password(password):
            raise ValueError("Неверный пароль")
        self._user = user
        print(f"Вы вошли как '{username}'")
        

    def handle_show_portfolio(self, args):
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
        
    def _show_portfolio(self, base: str):
        currencies.get_currency(base)
        portfolio = self._portfolio_repo.find_by_user(self._user.user_id) 
        if not portfolio:
            raise ValueError("Портфель пользователя не найден")
        if not portfolio.is_wallets_exists():
            print("У вас нет кошельков")
            return
        print(f"Портфель пользователя '{self._user.username}' (база: {base}):")
        portfolio.get_total_value(self._get_rate, base)

    def handle_buy(self, args):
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
    def _buy(self, currency, amount):
        currencies.get_currency(currency)
        
        portfolio = self._portfolio_repo.find_by_user(self._user.user_id) 
        if not portfolio:
            raise ValueError("Портфель пользователя не найден")
        
        rate = self._get_rate(currency, self._base_currency, False)
        if rate is None:
            return
        
        wallet = portfolio.get_wallet(currency)
        if not wallet:
            portfolio.add_currency(currency)
            wallet = portfolio.get_wallet(currency)

        info = wallet.get_balance_info()
        wallet.deposit(amount)

        self._portfolio_repo.update(portfolio)

        print(f"Покупка выполнена: {amount} {currency} "\
              f"по курсу {rate} {self._base_currency}/{currency}")
        print("Изменения в портфеле: ")
        print(f'{currency}: было {info["balance"]} -> стало {info["balance"] + amount}')
        print(f"Оценочная стоимость покупки: {amount * rate} {self._base_currency}")
        return rate

    def handle_sell(self, args):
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
    def _sell(self, currency: str, amount: float | int):
        currencies.get_currency(currency)

        portfolio = self._portfolio_repo.find_by_user(self._user.user_id)
        if not portfolio:
            raise ValueError("Портфель пользователя не найден")
        
        rate = self._get_rate(currency, self._base_currency, False)
        if rate is None:
            return
        
        wallet = portfolio.get_wallet(currency)
        if not wallet:
            print(f"У вас нет кошелька {currency}. " \
                "Добавьте валюту: она создаётся автоматически при первой покупке."
            )
            raise ValueError("Отсутствие кошелька")

        info = wallet.get_balance_info()
        wallet.withdraw(amount)

        self._portfolio_repo.update(portfolio)

        print(f'Продажа выполнена: {amount} {currency} по курсу' \
              f' {rate} {self._base_currency}/{currency}')
        print("Изменения в портфеле:")
        was = info["balance"]
        become = info['balance'] - amount
        print(f"- {currency}: было {was} → стало {become}")
        print(f"Оценочная выручка: {amount * rate} {self._base_currency}")
        return rate
    
    def handle_get_rate(self, args):
        if len(args) != 5:
            raise ValueError("Неправильная команда")
        
        if args[1] != "--from":
            raise ValueError("Первый аргумент: --from <str>")
        
        if args[3] != "--to":
            raise ValueError("Второй аргумент: --to <str>")
        
        fromArg = args[2]
        toArg = args[4]
        self._get_rate(fromArg, toArg, True)

    def _get_rate(self, fromArg: str, toArg: str, is_printed: bool):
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

        if is_printed:
            print(f'Курс {fromArg} -> {toArg}: {info["rate"]}' \
                f'(обновлено: {info["updated_at"]})')

        return info["rate"]

    def handle_update_rates(self, args):
        if len(args) == 1:
            self._updater.run_update()
            return

        if len(args) == 3:
            if args[1] != "--source":
                raise ValueError("Первый аргумент: --source <str>")
            
            self._updater.run_update_by_source(args[2])
            return
        
        raise ValueError("Неправильный ввод")

    def handle_show_rates(self, args):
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

    def _show_rates(self, currency, top):
        from_to = None
        if currency is not None:
            currencies.get_currency(currency)
            from_to = currency + "_" + self._base_currency
        info, last_refresh = self._rate_repo.show_rates(from_to, top)
        print(f"Rates from cache (updated at {last_refresh}):")
        for course in info:
            rate = course[1]["rate"]
            print(f"- {course[0]}: {rate}")
