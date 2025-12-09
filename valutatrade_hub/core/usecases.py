
import valutatrade_hub.core.currencies as currencies
import valutatrade_hub.core.models as models
import valutatrade_hub.core.utils as u
import valutatrade_hub.decorators as dec
from valutatrade_hub.infra.database import PortfolioDatabase, RateDatabase, UserDatabase
from valutatrade_hub.infra.settings import SettingsLoader


def handle_register(args, user_repo, portfolio_repo):
    if len(args) != 5:
        raise ValueError("Неправильный ввод")
    
    if args[1] != "--username":
        raise ValueError("Первый аргумент: --username <name>")
    if args[3] != "--password":
        raise ValueError("Второй аргумент: --password <str>")
    username = args[2]
    password = args[4]
    register(username, password, user_repo, portfolio_repo)    

def register(
        username: str, 
        password: str, 
        user_repo: UserDatabase,
        portfolio_repo: PortfolioDatabase
        ):
    user = user_repo.find(username)
    if user is not None:
        raise ValueError(f"Имя пользователя '{username}' уже занято")
    id = user_repo.get_next_id()
    
    new_user = models.User(
        id, 
        username, 
        password=password, 
    )
    
    user_repo.add(new_user)
    portfolio_repo.add(models.Portfolio(id))

    print(f"Пользователь '{username}' зарегистрирован (id={id})." \
          f"Войдите: login --username {username} --password ****")


def handle_login(args, user_repo):
    if len(args) != 5:
        raise ValueError("Неправильный ввод")
    
    if args[1] != "--username":
        raise ValueError("Первый аргумент: --username <name>")
    if args[3] != "--password":
        raise ValueError("Второй аргумент: --password <str>")
    username = args[2]
    password = args[4]
    user = login(username, password, user_repo)
    return user

def login(username, password, user_repo: UserDatabase):
    user = user_repo.find(username)
    if not user:
        raise ValueError(f"Пользователь '{username}' не найден")

    if not user.verify_password(password):
        raise ValueError("Неверный пароль")
    
    print(f"Вы вошли как '{username}'")
    return user

def handle_show_portfolio(args, user, portfolio_repo):
    base = "USD"
    if len(args) == 3:
        if args[1] == "--base":
            base = args[2]
        else:
            raise ValueError("Неправильная команда")
    elif len(args) != 1:
        raise ValueError("Неправильная команда")
    
    if user is None:
        raise ValueError("Сначала выполните логин")
        
    show_portfolio(user, base, portfolio_repo)
        
def show_portfolio(user: models.User, base: str, portfolio_repo: PortfolioDatabase):
    portfolio = portfolio_repo.find_by_user(user.user_id) 
    if not portfolio:
        raise ValueError("Портфель пользователя не найден")
    
    wallets = portfolio["wallets"]
    if not wallets:
        print("Нет кошельков")

    print(f"Портфель пользователя '{user.username}' (база: {base}):")
    wallet_sum = 0 # TODO: change
    for key, value in wallets.items():
        amount = value["balance"]
        rate = calculate_rate(key, base)
        print(f"- {key}: {amount} -> {rate * amount} {base}")
        wallet_sum += rate * amount
    print("---------------------------------")
    print(f"Итог: {wallet_sum} {base}")

def calculate_rate(fromCurrency, toCurrency):
    pass

def handle_buy(args, user, portfolio_repo):
    if len(args) != 5:
        raise ValueError("Неправильная команда")
    
    if args[1] != "--currency":
        raise ValueError("Первый аргумент: --currency <str>")
    
    if args[3] != "--amount":
        raise ValueError("Второй аргумент: --amount <float>")
    
    currency = args[2]
    amount = u.parse_str_to_numeric(args[4])
    
    if not user:
        raise ValueError("Сначала выполните логин")
    
    buy(user, currency, amount, portfolio_repo)

@dec.log_action
def buy(user, currency, amount, portfolio_repo: PortfolioDatabase):
    currencies.get_currency(currency)
    
    portfolio = portfolio_repo.find_by_user(user.user_id) 
    if not portfolio:
        raise ValueError("Портфель пользователя не найден")
    
    rate = 1500 #TODO: change get_rate
    
    wallet = portfolio.get_wallet(currency)
    if not wallet:
        wallet = portfolio.add_currency(currency)

    info = wallet.get_balance_info()
    wallet.deposit(amount)

    portfolio_repo.update(portfolio)

    print(f"Покупка выполнена: {amount} {currency} по курсу {rate} USD/{currency}")
    print("Изменения в портфеле: ")
    print(f'{currency}: было {info["balance"]} -> стало {info["balance"] + amount}')
    print(f"Оценочная стоимость покупки: {amount * rate} USD")
    return rate

def handle_sell(args, user, portfolio_repo):
    if len(args) != 5:
        raise ValueError("Неправильная команда")
    
    if args[1] != "--currency":
        raise ValueError("Первый аргумент: --currency <str>")
    
    if args[3] != "--amount":
        raise ValueError("Второй аргумент: --amount <float>")
    
    currency = args[2]
    amount = u.parse_str_to_numeric(args[4])
    
    if not user:
        raise ValueError("Сначала выполните логин")
    
    sell(user, currency, amount, portfolio_repo)

@dec.log_action
def sell(user, currency, amount, portfolio_repo: PortfolioDatabase):
    currencies.get_currency(currencies)

    portfolio = portfolio_repo.find_by_user(user.user_id)
    if not portfolio:
        raise ValueError("Портфель пользователя не найден")
    
    rate = 1500 #TODO: change get_rate
    
    wallet = portfolio.get_wallet(currency)
    if not wallet:
        print(f"У вас нет кошелька {currency}" \
            "Добавьте валюту: она создаётся автоматически при первой покупке."
        )
        raise

    info = wallet.get_balance_info()
    wallet.withdraw(amount)

    portfolio_repo.update(portfolio)

    print(f'Продажа выполнена: {amount} {currency} по курсу {rate} USD/BTC')
    print("Изменения в портфеле:")
    print(f"- {currency}: было {info["balance"]} → стало {info['balance'] - amount}")
    print(f"Оценочная выручка: {amount * rate} USD")
    return rate
    
def handle_get_rate(args, rate_repo, settings):
    if len(args) != 5:
        raise ValueError("Неправильная команда")
    
    if args[1] != "--from":
        raise ValueError("Первый аргумент: --from <str>")
    
    if args[3] != "--to":
        raise ValueError("Второй аргумент: --to <str>")
    
    fromArg = args[2]
    toArg = args[4]
    get_rate(fromArg, toArg, rate_repo, settings)

def get_rate(fromArg: str, 
             toArg: str, 
             rate_repo: RateDatabase,
             settings: SettingsLoader):
    currencies.get_currency(fromArg)
    currencies.get_currency(toArg)

    course = fromArg + "_" + toArg
    ttl = settings.get("rate_ttl")
    
    info = rate_repo.get(course, ttl)

    print(f'Курс {fromArg} -> {toArg}: {info["rate"]}' \
        f'(обновлено: {info["updated_at"]})')

    return info["rate"], info["updated_at"]
