import os
from datetime import datetime, timedelta

import valutatrade_hub.core.constant as const
import valutatrade_hub.core.models as models
import valutatrade_hub.core.utils as u


def handle_register(args):
    if len(args) != 5:
        raise ValueError("Неправильный ввод")
    
    if args[1] != "--username":
        raise ValueError("Первый аргумент: --username <name>")
    if args[3] != "--password":
        raise ValueError("Второй аргумент: --password <str>")
    username = args[2]
    password = args[4]
    register(username, password)    

def register(username, password):
    users = u.load_users()
    for user in users:
        if user.get("username", "") == username:
            raise ValueError(f"Имя пользователя '{username}' уже занято")
    
    id = 0
    if len(users) != 0:
        last_user = users[len(users) - 1]
        id = last_user.get("user_id", 0) + 1
    
    new_user = models.User(
        id, 
        username, 
        password=password, 
    )
    users.append(new_user.to_dict())
    u.save_users(users)
    
    portfolios = u.load_portfolio()
    portfolio = models.Portfolio(id)
    portfolios.append(portfolio.to_dict())
    u.save_porfolio(portfolios)

    print(f"Пользователь '{username}' зарегистрирован (id={id})." \
          f"Войдите: login --username {username} --password ****")


def handle_login(args):
    if len(args) != 5:
        raise ValueError("Неправильный ввод")
    
    if args[1] != "--username":
        raise ValueError("Первый аргумент: --username <name>")
    if args[3] != "--password":
        raise ValueError("Второй аргумент: --password <str>")
    username = args[2]
    password = args[4]
    user = login(username, password)
    return user

def login(username, password):
    users = u.load_users()
    user_found = None
    for user in users:
        if user.get("username", "") == username:
            user_found = user
    
    if not user_found:
        raise ValueError(f"Пользователь '{username}' не найден")
    
    objUser = models.User.from_dict(user_found)
    if not objUser.verify_password(password):
        raise ValueError("Неверный пароль")
    
    print(f"Вы вошли как '{username}'")
    return objUser

def handle_show_portfolio(args, user):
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
        
    show_portfolio(user, base)
        
def show_portfolio(user: models.User, base: str):
    portfolios = u.load_portfolio()
    portfolio_found = None
    for portfolio in portfolios:
        if portfolio["user_id"] == user.user_id:
            portfolio_found = portfolio
    
    if not portfolio_found:
        raise ValueError("Портфель пользователя не найден")
    
    wallets = portfolio_found["wallets"]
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

def handle_buy(args, user):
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
    
    buy(user, currency, amount)

def buy(user, currency, amount):
    portfolios = u.load_portfolio()
    portfolio_found = None
    pos = 0
    for i, portfolio in enumerate(portfolios):
        if portfolio["user_id"] == user.user_id:
            portfolio_found = portfolio
            pos = i
            break
    
    if not portfolio_found:
        raise ValueError("Портфель пользователя не найден")
    
    course = 1500 #TODO: change get_rate
    
    portfolio = models.Portfolio.from_dict(portfolio_found)
    
    wallet = portfolio.get_wallet(currency)
    if not wallet:
        wallet = portfolio.add_currency(currency)

    info = wallet.get_balance_info()
    wallet.deposit(amount)

    portfolios[pos] = portfolio.to_dict()
    u.save_porfolio(portfolios)

    print(f"Покупка выполнена: {amount} {currency} по курсу {course} USD/{currency}")
    print("Изменения в портфеле: ")
    print(f'{currency}: было {info["balance"]} -> стало {info["balance"] + amount}')
    print(f"Оценочная стоимость покупки: {amount * course} USD")

def handle_sell(args, user):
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
    
    sell(user, currency, amount)

def sell(user, currency, amount):
    portfolios = u.load_portfolio()
    portfolio_found = None
    pos = 0
    for i, portfolio in enumerate(portfolios):
        if portfolio["user_id"] == user.user_id:
            portfolio_found = portfolio
            pos = i
            break

    if not portfolio_found:
        raise ValueError("Портфель пользователя не найден")
    
    course = 1500 #TODO: change get_rate
    
    portfolio = models.Portfolio.from_dict(portfolio_found)
    wallet = portfolio.get_wallet(currency)
    if not wallet:
        print(f"У вас нет кошелька {currency}" \
            "Добавьте валюту: она создаётся автоматически при первой покупке."
        )

    info = wallet.get_balance_info()

    wallet.withdraw(amount)

    portfolios[pos] = portfolio.to_dict()
    u.save_porfolio(portfolios)

    print(f'Продажа выполнена: {amount} {currency} по курсу 59800.00 USD/BTC')
    print("Изменения в портфеле:")
    print(f"- {currency}: было {info["balance"]} → стало {info['balance'] - amount}")
    print(f"Оценочная выручка: {amount * course} USD")
    
def handle_get_rate(args):
    if len(args) != 5:
        raise ValueError("Неправильная команда")
    
    if args[1] != "--from":
        raise ValueError("Первый аргумент: --from <str>")
    
    if args[3] != "--to":
        raise ValueError("Второй аргумент: --to <str>")
    
    fromArg = args[2]
    toArg = args[4]
    get_rate(fromArg, toArg)

def get_rate(fromArg: str, toArg: str):
    course = fromArg + "_" + toArg
    rates = u.load_rates()

    info = rates.get(course)
    updated_at = info.get("updated_at",
                           datetime.now() - timedelta(seconds=const.RATE_TTL_SEC))
    if not info or datetime.now() > updated_at + timedelta(seconds=const.RATE_TTL_SEC):
        info = parser(course)
        rates[course] = info

    print(f'Курс {fromArg} -> {toArg}: {info["rate"]}' \
        f'(обновлено: {info["updated_at"]})'
    )

def parser(course):
    pass